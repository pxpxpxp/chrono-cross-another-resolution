"""Verify PS1, R12, R13 and R14 against private unscaled P6 captures from separate boots."""
from pathlib import Path
from collections import Counter
import csv
import sys

import numpy as np
from test_ps1_live_bars import bars

WEAPONS = [i for i in range(32,123) if i not in (86,94,100,109,116)]
LINES = (116,140,164,176,188)


def read(folder, build, key):
    with (folder/f'{build}1{key}.ppm').open('rb') as f:
        assert f.readline()==b'P6\n'
        w,h=map(int,f.readline().split())
        assert (w,h)==(512,480 if build=='A' else 240) and f.readline()==b'255\n'
        return np.frombuffer(f.read(),np.uint8).reshape(h,w,3)


def ink(image, rail, shift=0):
    s=len(image)//240
    top=rail-9+shift
    # This slice includes the line itself. Stock and 240p rules are dimmer
    # than the text. Check their coverage independently of the ink.
    rule=image[rail*s:(rail+1)*s,82:206,1]
    assert np.all((rule>90).sum(axis=1)>98)
    band=image[s*top:s*(top+11),82:210]
    pixels=band.min(2)>145
    yy,xx=np.where(pixels)
    assert len(xx)>0
    return pixels,(int(xx.min()+82),int(xx.max()+82),int(yy.min()+s*top),int(yy.max()+s*top))


def rows(folder):
    for menu,offset,short,long in [('Status',0,'lr','status'),('Equipment',8,'er','equipped')]:
        for j in range(23+len(WEAPONS)):
            if j<23:
                name=long+f'{j:02}'
                ids=[(k+2,186+3*j+k) for k in range(3)]
            else:
                w=WEAPONS[j-23]
                name=short+f'{w:03}'
                ids=[(0,w)]
                if w<60:
                    ids.append((1,150+w-32))
            a,b,d=[read(folder,v,name) for v in 'ABD']
            if not offset:
                assert np.array_equal(b[96:192,42:218],d[96:192,42:218]),name
            for slot,ident in ids:
                rail=LINES[slot]+offset
                _,stock=ink(a,rail)
                earlier,prev=ink(b,rail,-2 if offset else 0)
                after,now=ink(d,rail)
                assert np.array_equal(earlier,after),(menu,ident)
                assert stock[2]-2*rail==-15 and now[2]-rail==-8,(name,slot,stock,now)
                assert (stock[3]-2*rail,now[3]-rail) in [(-2,-2),(2,0)],(name,ident,stock,now)
                yield (menu,ident,slot+1,rail,*stock,*prev,*now)


def check(folder,dest):
    data=list(rows(folder))
    assert len(data)==len(set((r[0],r[1]) for r in data))==366
    for screen in ('Status','Equipment'):
        subset=[r for r in data if r[0]==screen]
        assert {r[1] for r in subset}==set(WEAPONS+list(range(150,178))+list(range(186,255)))
        print(screen,len(subset),'item IDs. R14 last bright row relative to line',
              dict(Counter(r[-1]-r[3] for r in subset)),'rightmost X',max(r[-3] for r in subset))
    with dest.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['screen','id','slot','rule240']+
                        [f'{s}_{d}' for s in ['ps1','r12','r14'] for d in ['left','right','top','bottom']])
        writer.writerows(data)
    for shot,offset in [('serge',0),('kidstatus',0),('armor',8),('kidgear',8),('acc',0),('slot1',8)]:
        a,b,c,d=[read(folder,k,shot) for k in 'ABCD']
        if not offset:
            assert np.array_equal(b[96:192,42:218],d[96:192,42:218])
        for line in LINES[:5 if shot in ('acc','slot1') else 2]:
            prior,_=ink(c,line+offset,-2)
            new,_=ink(d,line+offset)
            assert np.array_equal(prior,new),(shot,line)
        if shot in ('serge','kidstatus','armor','kidgear'):
            def y_bottom(im):
                scale=len(im)//240
                bright=im[(129+offset)*scale:(142+offset)*scale,93:101].min(2)>145
                return int(np.where(bright)[0].max()+scale*(129+offset))
            result=list(map(y_bottom,[a,b,c,d]))
            assert result==[282+2*offset,140 if not offset else 146,138+offset,140+offset]
            print(shot,'y bottom PS1/R12/R13/R14',*result,'rule 240p',140+offset)
        assert np.array_equal(bars(a,169,35,2),bars(d,169,35,1))
        assert bars(d,169,35,1).sum()==39
    for i in range(6):
        gear=read(folder,'D','retgear'+str(i))
        assert np.array_equal(gear[96:192,42:218],read(folder,'D','kidstatus')[96:192,42:218])
    print('Six Status reentries retained the same Kid gear panel.')


def compare_video(folder,path):
    """One frame at 9.9 seconds in the previous three-column R13 edit, decoded as rgb24."""
    ref=np.fromfile(path,np.uint8).reshape(1404,2496,3).astype(np.float32)
    for i in range(3):
        left=24+824*i
        upper=ref[188:788,left:left+800][321:358,126:253]
        detail=ref[914:1218,left:left+800]
        scores=[]
        for k in 'ABC':
            a=read(folder,k,'serge')
            f=len(a)//240
            def resize(img,height):
                return img[((np.arange(height)+.5)*len(img)/height).astype(int)[:,None],
                           ((np.arange(800)+.5)*img.shape[1]/800).astype(int)]
            full=resize(a,600)[321:358,126:253]
            crop=resize(a[122*f:147*f,75:180],304)
            scores.append([np.abs(upper-full).mean(),np.abs(detail-crop).mean()])
        scores=np.array(scores)
        assert np.all(scores.argmin(0)==i) and np.all(scores[i]<6)
        print('Column',i+1,'full and detail RGB mean absolute errors vs PS1/R12/R13',
              np.round(scores.T.astype(float),2).tolist())


def check_motion(folder):
    """Direct RGB565 clips. Background shading changes as the model moves."""
    focus={'serge':[140],'dagger':[116],'armor':[148],'kidgear':[124],
           'acc':[164,176,188],'slots':[172,184,196]}
    for k in 'ABCD':
        f=2 if k=='A' else 1
        for shot,rails in focus.items():
            frames=np.memmap(folder/f'{k}1{shot}.raw',dtype='<u2',mode='r').reshape(165,240*f,512)
            for rail in rails:
                region=frames[:,f*(rail-11):f*(rail+1),82:194]
                bright=((region>>11)>17)&(((region>>5)&63)>36)&((region&31)>17)
                assert bright[-1].any() and np.all(bright==bright[-1]),(k,shot,rail)
    print('Six clips per build, 165 frames each. Bright ink stable in all 40 focus regions.')


if __name__=='__main__':
    root=Path(sys.argv[1])
    check(root,Path(sys.argv[2]))
    if len(sys.argv)>=4:
        compare_video(root,Path(sys.argv[3]))
    if len(sys.argv)==5:
        check_motion(Path(sys.argv[4]))
