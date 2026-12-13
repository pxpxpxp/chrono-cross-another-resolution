"""R18 live preflight. Inputs are local emulator captures and the private BPS pair."""
import csv
from collections import Counter,defaultdict
from pathlib import Path
from string import ascii_letters,digits
import sys

import numpy as np
from cached_text import CHARS
from native_items import descriptor,graphics
from ps1_tracking_pixels import pair_gap
import test_ps1_font_trace as gpu
from test_ps1_live_native import replay,prompts
from test_ps1_live_caption import quads,letters,captures,check_hp,SCENES
from test_ps1_live_rails import WEAPONS,LINES,ink,read
from verify_r18 import DISCS
from hashlib import sha256


def write(path,fields,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def atlas(root,tag):
    vram=np.fromfile(root/(tag+'.vrm'),'<u2').reshape(512,1024)
    words=vram[:160,512:576]
    colors=vram[176,512:528]
    tex=np.stack([(words>>(4*i))&15 for i in range(4)],axis=-1).reshape(160,256)
    rgb=np.stack([(colors>>i)&31 for i in (0,5,10)],axis=-1).astype(int)
    return tex,rgb


def cells(root,tag):
    gpu.root=root
    screen=gpu.pixels(tag)
    # Only the first VRAM sample is kept during the long scrolling run.
    tex,cl=atlas(root,tag[:3]+'item01' if '-item' in tag else tag)
    commands=gpu.frames(tag,False)[0]
    assert not gpu.white(commands)
    cmds=[q for q in quads(commands) if q[4]==0x2c20]
    passes=1 if tag.startswith('A') else 2
    assert len(cmds)%passes==0
    for i in range(0,len(cmds),passes):
        x,y,w,h,_,u,v,gain=cmds[i]
        y0=y+(20 if passes==1 else 10)
        img=np.zeros((h,w),int)
        for j,(X,Y,W,H,_,U,V,G) in enumerate(cmds[i:i+passes]):
            assert (X,Y,W,U,V)==(x,y,w,u,v+j)
            ix=tex[V:V+H*passes:passes,U:U+w]
            rgb=np.minimum(31,cl*G//128)
            packed=rgb[:,0]*2048+rgb[:,1]*64+rgb[:,2]
            img[:H]=np.where(ix>0,packed[ix],img[:H])
        actual=screen[y0:y0+h,x:x+w]
        assert img.shape==actual.shape and img.any()
        yield x,y0,img,actual,u+(v<<8)


def names(root,ids,output):
    rows=[]
    names=sorted(p.stem.split('name')[1] for p in root.glob('A1-name*.raw'))
    assert len(names)==16 and set(''.join(names))==set(ascii_letters+digits)
    totals=Counter()
    for word in names:
        original=None
        for key in ('A1','R2','R8'):
            scale=2 if key=='A1' else 1
            run=sorted([c for c in cells(root,key+'-name'+word) if c[1]<46*scale],key=lambda a:a[0])
            assert len(run)==6
            if original is None:
                original=run
            gaps=[pair_gap(a[:3],b[:3],1) for a,b in zip(run,run[1:])]
            assert min(gaps)>=(0 if key=='A1' else 1)
            totals[key,'touch']+=gaps.count(0)
            for j,(x,y,expected,frame,uv) in enumerate(run):
                mask=expected>0
                assert ids[uv]==word[j] and np.array_equal(frame[mask],expected[mask])
                assert y==(70+int(word[j] in '57'))*scale//2 and x-original[j][0]==(0 if key=='A1' else word[:j+1].count('t'))
                totals[key,'texels']+=int(mask.sum())
                yy,xx=np.where(mask)
                if word[j] in 'Mm':
                    bright=((frame[13 if scale==2 else 6]>>5)&63)>=28
                    assert np.count_nonzero(bright & ~np.r_[False,bright[:-1]])==3
                rows.append((key,word,j+1,word[j],x,y,x+xx.min(),x+xx.max(),y+yy.min(),
                             y+yy.max(),mask.sum(),gaps[j] if j<5 else ''))
    print('Main, 16 temporary names per boot, all letters and digits. RGB565 exact.')
    for key in ('A1','R2','R8'):
        print(key,totals[key,'texels'],'ink pixels,',totals[key,'touch'],'of 80 pairs touch')
    write(output/'ps1-r18-names.csv','run name position character x y first_x last_x first_y last_y ink gap_after',rows)


def items(base,ids,output):
    ledger=[]
    for slot in [*range(1,54),*range(61,65),251]:
        gear=slot==251
        folder=base/('tight' if gear else 'items')/'trace'
        suffix='gear251' if gear else 'item%02d'%slot
        previous=None
        for key in ('A1','R2','R8'):
            stock=key=='A1'
            scale=2 if stock else 1
            run=list(cells(folder,key+'-'+suffix))
            if stock:
                previous=run
            assert len(previous)==len(run)
            rail=[]
            groups=defaultdict(list)
            words=Counter()
            for j,(x,y,a,b,u) in enumerate(run):
                X,Y,_,_,U=previous[j]
                assert U==u
                left=x<220
                if not stock and not gear:
                    assert Y//2==y
                    shift=-4 if slot==6 and not left else 25 if slot==51 and not left and y==177 else 0
                    assert 0<=x-X-shift<=5
                if not stock and gear:
                    assert y-Y//2 in ((0,4,8) if not left else (0,-4))
                diff=(a>0)&(a!=b)
                if diff.any():
                    # The native list rule overwrites part of the descender.
                    # Require the exact same glyph occurrences to be affected.
                    assert left and ids[u] in 'gyp' and (b[diff]==40082).all()
                    rail.append(j)
                if not left:
                    words[ids.get(u,'?')]+=1
                if not gear or not left:
                    start=33 if left else 180 if gear else 177
                    spacing=8 if gear and stock else 12
                    groups[left,(y//scale-start)//spacing].append((x,y,a))
            if stock:
                expected_rail=rail
            assert expected_rail==rail
            gaps=[]
            for line in groups.values():
                line.sort(key=lambda r:r[0])
                for a,b in zip(line,line[1:]):
                    gap=pair_gap(a,b,1)
                    if gap is not None:
                        gaps.append(gap)
            if not stock:
                assert min(gaps)>=1
            desc=[(x,y,a) for x,y,a,b,u in run if x>=220]
            first=min(x+np.where(a)[1].min() for x,y,a in desc)
            end=max(x+np.where(a)[1].max()+1 for x,y,a in desc)
            if not stock:
                assert (256 if gear else 241)<=first and end<=(485 if gear else 490)
            ledger.append((key,suffix,len(run),len(rail),len(gaps),gaps.count(0),first,end,words['J'],words['j']))
    for k in ('A1','R2','R8'):
        subset=[r for r in ledger if r[0]==k]
        print(k,'57 Key Item selections including dummy 64 and Equipment 251.',
              'Cells, rule crossings, comparable pairs, contacts, J and j',
              *(sum(r[i] for r in subset) for i in (2,3,4,5,8,9)))
    write(output/'ps1-r18-inventory.csv','run selection glyphs rule_crossings pairs touching first_ink_x exclusive_end_x J j',ledger)


def panels(base,stock,prior,control):
    out=base/'run'/'trace'
    prompts(stock,out)
    for mb in (2,8):
        replay(control,out,mb)
    origins=[]
    for scene in SCENES:
        a,ref=captures(stock,scene,True)
        r17,old=captures(prior,scene)
        active,new=captures(out,scene)
        diff=r17!=active
        if scene=='gear':
            assert diff.sum()==816
            for x,y,w,h in [(74,107,46,7),(77,131,36,6),(75,155,72,6),(285,22,52,7)]:
                diff[y:y+h,x:x+w]=False
        else:
            assert old==new
        assert not diff.any()
        origins.extend(letters(ref[0],new[0],scene))
        if scene in ('party','elements','status','gear'):
            check_hp(a,r17,active,scene)
    assert len(origins)==912
    print('11 scenes, 15 samples each, 912 stock Y origins halved. R17 to R18 changed only Equipment headings.')
    root=base/'compare'/'trace'
    for tag in 'main profile equipped armor accessories use useitem allocate remove items customize fieldpad battlepad'.split():
        gpu.root=root
        frames=[]
        for key in ('A1','R2','R8'):
            cmd=gpu.frames(key+'-'+tag,False)[0]
            assert not gpu.white(cmd)
            frames.append(list(quads(cmd)))
        for i in (1,2):
            if tag=='profile' and i==2:
                # A retained image without fresh text commands in this sample.
                a,b=[gpu.pixels(p+'-profile') for p in ('R2','R8')]
                assert np.array_equal(a[118:206,56:201],b[118:206,56:201])
            else:
                list(letters(frames[0],frames[i],'party' if tag=='main' else tag))
    print('13 additional samples per boot, both Controller pages. Expanded Profile text checked by image.')


def rails(stock,new):
    for menu,offset,short,long in [('Status',0,'lr','status'),('Equipment',8,'er','equipped')]:
        checks=Counter()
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
            a,d=read(stock,'A',name),read(new,'B',name)
            for slot,ident in ids:
                rail=LINES[slot]+offset
                _,ref=ink(a,rail)
                _,fit=ink(d,rail)
                checks[(ref[2]-2*rail,fit[2]-rail,ref[3]-2*rail,fit[3]-rail)]+=1
        assert checks=={(-15,-8,-2,-2):110,(-15,-8,2,0):73}
        print(menu,'183 gear IDs, 110 clear above rule and 73 descend to rule')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    base,stock,prior,control,gear,output=map(Path,sys.argv[1:])
    patch=next((base/'build').glob('*Disc1.bps')).read_bytes()
    assert sha256(patch).hexdigest()==DISCS[1][1]
    tab=graphics(patch)[0x8d3c:]
    ids={descriptor(tab,CHARS[ch])[2]:ch for ch in ascii_letters+digits}
    names(base/'compare'/'trace',ids,output)
    rails(gear,base/'gears'/'still')
    panels(base,stock,prior,control)
    items(base,ids,output)
