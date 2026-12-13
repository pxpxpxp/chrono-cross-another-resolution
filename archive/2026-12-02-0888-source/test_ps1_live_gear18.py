"""US stock (A1), R17 (D1) and R18 (F1) at the same native screen coordinates."""
from pathlib import Path
from mmap import mmap, ACCESS_READ
from struct import unpack_from
import csv
import sys

import numpy as np
from ps1_gear18 import SOURCE, rows, clean, nibble
from test_ps1_live_headings import LIST, CLIPS, read
from test_ps1_live_native import prompts


def boxes(view):
    # Union of visible R17 and R18 extents, no image registration or fitting.
    for k,(name,x,w,h) in enumerate((('Weapon',74,46,7),('Armor',77,36,6),
                                    ('Accessories',75,72,6))):
        yield name,x,198+16*(view in LIST)+48*k,w,h
    if view in LIST:
        name=LIST[view]
        x,w,h={'Weapons':(285,52,7),'Armor':(289,36,6),'Accessories':(286,72,6)}[name]
        yield name,x,45,w,h


def test(stock,pair,checks,reftrace,disc,out):
    with disc.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
        art,_=clean(src)
    pal=np.array([(int(c&31)*255//31,((c>>5)&31)*2*255//63,((c>>10)&31)*255//31)
                  for c in unpack_from('<16H',art,0x1824+32)])
    masks={}
    scores=[]

    def match(shot,word,x,y,mask=None):
        u,v,w,h=SOURCE[word]
        if len(shot)==480:
            grid=np.array([[nibble(art,u+i,v+j) for i in range(w)] for j in range(h)])
        else:
            grid=np.array(rows(art,word))
        m=grid!=0
        cell=shot[y:y+len(grid),x:x+w]
        assert np.array_equal(cell[m],pal[grid[m]]),(word,x,y,len(shot))
        if mask is not None:
            mask[y:y+len(grid),x:x+w]|=m

    def ink(shot,name,x,sy,mask=None):
        original=len(shot)==480
        y=sy if original else sy//2
        if name=='Weapons':
            match(shot,'Weapon',x,y,mask)
            match(shot,'s',331,48 if original else 23,mask)
        else:
            match(shot,name,x,y,mask)

    def paths(view):
        return [pair/'still'/(p+'1'+view+'.ppm') for p in 'DF']
    for view in ('serge','kidstatus','acc',*LIST,*('retgear'+str(i) for i in range(6))):
        a,b=map(read,paths(view))
        delta=np.any(a!=b,axis=2)
        outside=delta.copy()
        mask=np.zeros_like(delta)
        original=None
        if not view.startswith('retgear'):
            header,data=(stock/'still'/('A1'+view+'.ppm')).read_bytes().split(b'255\n',1)
            assert header==b'P6\n512 480\n'
            original=np.frombuffer(data,np.uint8).reshape(480,512,3)
        for name,x,sy,w,h in boxes(view):
            y=sy//2
            ink(b,name,x,sy,mask)
            area=np.s_[y:y+h,x:x+w]
            assert outside[area].any(),(view,name,x)
            outside[area]=False
            if original is not None:
                ink(original,name,x,sy)
                target=original[2*y:2*(y+h),x:x+w].reshape(h,2,w,3).mean(axis=1)
                before,after=[np.abs(im[area]-target).mean() for im in (a,b)]
                assert after<before,(view,name,before,after)
                scores.append((view,name,x,sy,y,w,h,round(before,3),round(after,3)))
        assert not outside.any(),(view,np.argwhere(outside)[:4])
        masks[view]=delta,mask
        print(view,delta.sum(),'changed pixels inside headings only')
    assert len(scores)==37
    with out.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(('view','heading','x','stock_y','r18_y','box_w','box_h','r17_rgb_mae','r18_rgb_mae'))
        writer.writerows(scores)
    old,new=np.mean([s[-2:] for s in scores],axis=0)
    print('37 matched crops. Mean RGB absolute error %.3f to %.3f (%.1f%% lower)'%
          (old,new,100*(1-new/old)))
    for view in ['party','retmenu',*('retfield'+str(i) for i in range(6))]:
        a,b=paths(view)
        assert a.read_bytes()==b.read_bytes(),view
    print('Initial party, six field returns and reopened party identical')
    for tag,view in CLIPS.items():
        a,b=[np.memmap(pair/'movie'/(key+'1'+tag+'.raw'),mode='r',dtype='<u2').reshape(-1,240,512)
             for key in 'DF']
        assert len(a)==len(b)==165
        delta,mask=masks[view]
        rgb=read(paths(view)[1]).astype(np.uint16)
        rgb565=((rgb[:,:,0]>>3)<<11)|((rgb[:,:,1]>>2)<<5)|(rgb[:,:,2]>>3)
        assert np.all((a!=b)==delta) and np.all(b[:,mask]==rgb565[mask]),tag
        print(tag,'165 paired frames, stable heading ink and no other changes')
    counts=[line.split() for line in (checks/'H8.counts').read_text().splitlines()]
    assert [r[0] for r in counts]==['boot','name','intro']+['party','status','return']*6+['reopen']
    assert all(int(r[1])>0 and int(r[2])==0 for r in counts)
    for i in range(6):
        shot=read(checks/'still'/('H8gear%d.ppm'%i))
        for name,x,sy,_,_ in boxes('kidstatus'):
            ink(shot,name,x,sy)
    print('8 MiB continuous Status, six heading matches, six returns and reopen')
    for tag,view in [('equip8','equip'),('armor8','armor'),('acc8','slot1')]:
        shot=read(stock/'still'/('K1'+tag+'.ppm'))
        for name,x,sy,_,_ in boxes(view):
            ink(shot,name,x,sy)
        print('8 MiB',tag,'all side and list heading ink matches')
    prompts(reftrace,checks/'trace')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    test(*map(Path,sys.argv[1:]))
