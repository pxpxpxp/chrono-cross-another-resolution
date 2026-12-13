"""Measure live US PS1 vs R16 and R17. No artwork, disc data or gameplay exported."""
import csv
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import test_ps1_font_trace as gpu
from ps1_caption import CAPTIONS
from test_ps1_live_native import prompts, replay

SCENES='party status kid gear elements allocate items customize controller load gamecard'.split()
PAL=(0x36b6,0x34f6,0x1832,0x2c20,0x2c28,0x2c3c)
WORDS={(pal,*rect):name for _,pal,words in CAPTIONS.values() for name,rect in words.items()}


def quads(cmds):
    for cmd in cmds:
        if cmd[0]>>24==0x64 and cmd[2]>>16 in PAL:
            yield (cmd[1]&65535,cmd[1]>>16,cmd[3]&65535,cmd[3]>>16,
                   cmd[2]>>16,cmd[2]&255,cmd[2]>>8&255,cmd[0]&255)
        if cmd[0]>>24!=0x2c or cmd[2]>>16 not in PAL:
            continue
        x,y=cmd[1]&65535,cmd[1]>>16
        yield (x,y,(cmd[3]&65535)-x,(cmd[5]>>16)-y,
               cmd[2]>>16,cmd[2]&255,cmd[2]>>8&255,cmd[0]&255)


def captures(root,scene,stock=False):
    gpu.root=root
    key=('A1-' if stock else 'H1-')+scene
    frames=gpu.frames(key)
    assert not any(gpu.white(frame) for frame in frames)
    return gpu.pixels(key),[list(quads(f)) for f in frames]


def letters(a,b,scene):
    # The third party member differs between clean boots. Exclude that name.
    def native(seq,scale):
        return [q for q in seq if q[4] in (0x2c20,0x2c28) and
                (scene not in ('party','elements') or q[1]<100*scale)]
    reform=iter(native(b,1))
    for x,y,w,h,c,u,v,g in native(a,2):
        X,Y,W,H,C,U,V,G=next(reform)
        assert (y//2,w,c,u)==(Y,W,C,U) and V in (v,v+1)
        if V==v:
            xx,yy,ww,hh,cc,uu,vv,gg=next(reform)
            assert (xx,yy,ww,cc,uu,vv)==(X,Y,W,C,U,V+1)
        assert 0<=X-x<=4
        yield (scene,x,y,X,Y,X-x,u,v,w,h,1 if V==v+1 else 2)
    assert next(reform,None) is None


def green(frame):
    return ((frame>>5)&63).astype(float)/2


def check_hp(a,h,j,scene):
    # Serge, starting values 243 / 243. Check the ink, not quad widths.
    dx=208 if scene in ('party','elements') else 0
    for img in (a,h,j):
        factor=len(img)//240
        mask=(green(img)[45*factor:52*factor,dx:dx+202]>=16).any(axis=0)
        edges=[]
        for left,right in [(78,115),(115,126),(126,164),(164,202)]:
            xs=np.flatnonzero(mask[left:right])+left
            edges.append((int(xs.min()),int(xs.max())))
        assert edges[:3]==[(79,109),(116,119),(127,157)],(scene,edges)
        assert edges[3][0]==167
    print(scene,'Serge HP blank columns at slash and before INNATE',6,7,9)


def align(stock,prior,out,folder):
    measures=[]
    traced=[]
    for scene in SCENES:
        a,ref=captures(stock,scene,True)
        h,old=captures(prior,scene)
        j,new=captures(out,scene)
        assert old==new and a.shape==(480,h.shape[1]) and h.shape==j.shape,scene
        if scene in ('party','elements','status','gear'):
            check_hp(a,h,j,scene)
        traced.extend(letters(ref[0],new[0],scene))
        regions=[]
        for x,y,w,b,c,u,v,g in ref[0]:
            name=WORDS.get((c,u,v,w,b))
            if not name:
                continue
            candidates=[(X,Y,W,H) for X,Y,W,H,C,U,V,G in new[0] if (C,U,V,W)==(c,u,v,w) and abs(X-x)<8]
            assert len(candidates)==1,(scene,name,candidates)
            X,Y,W,H=candidates[0]
            assert (X-x,Y-y//2)==(-1 if name=='M.RES' else 0,0)
            regions.append((name,x,y,w,b,X,Y,H,'GP0'))
        if scene=='allocate':
            # Left pane persists outside the final GP0 drawing area.
            # Registered by visible ink. No anchor inferred from the right pane.
            regions.append(('Element',20,25,46,10,20,12,5,'image'))
        allowed=np.zeros_like(h,dtype=bool)
        for name,x,y,w,b,X,Y,H,mode in regions:
            # Native capture includes 20 / 10 top rows. Compare to physical
            # stock scanline pairs in place, with no per-caption translation.
            y0=10+Y
            col=min(X,x)
            end=max(x,X)+w
            sl=np.s_[y0:y0+H,col:end]
            allowed[y0:y0+H,X:X+w]=True
            target=green(a[2*y0:2*(y0+H),col:end]).reshape(H,2,-1).mean(axis=1)
            before,after=[abs(green(f[sl])-target).mean() for f in (h,j)]
            measures.append((scene,name,mode,x,y,w,b,X,Y,H,X-x,2*Y-y,before,after))
        assert not ((h!=j)&~allowed).any(),scene
        print(scene,'changed RGB565 pixels',int((h!=j).sum()),'inside',len(regions),'regions')
    assert set(WORDS.values())=={r[1] for r in measures if r[2]=='GP0'}
    before,after=np.array([r[-2:] for r in measures]).T
    assert np.all(after<before)
    print('Fixed captions',len(measures),'improved',int((after<before).sum()),
          'mean green error per instance',round(before.mean(),4),'to',round(after.mean(),4))
    print('R16 to R17 selected textured draws agree on all 15 samples in each view.')
    print('Matched USFO glyphs',len(traced),'all Y=floor(PS1/2). X deltas',sorted(Counter(r[5] for r in traced).items()))
    with (folder/'ps1-r17-captions.csv').open('w') as f:
        log=csv.writer(f,lineterminator='\n')
        log.writerow('scene label evidence x480 y480 width height480 x240 y240 height240 deltaX deltaY480 greenMAE16 greenMAE17'.split())
        for r in measures:
            log.writerow([*r[:-2],*(f'{x:.4f}' for x in r[-2:])])
    with (folder/'ps1-r17-origins.csv').open('w') as f:
        log=csv.writer(f,lineterminator='\n')
        log.writerow('scene x480 y480 x240 y240 deltaX u v width height480 draws240'.split())
        log.writerows(traced)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    stock,prior,out,control,folder=map(Path,sys.argv[1:])
    align(stock,prior,out,folder)
    prompts(stock,out)
    for mb in (2,8):
        replay(control,out,mb)
    rows=[r.split() for r in (out.parent/'B2.counts').read_text().splitlines()]
    assert [r[0] for r in rows]=='boot name intro party status gear load elements items customize controller'.split()
    assert all(int(n)>0 and int(w)==0 for _,n,w in rows)
    print('2 MiB menu replay.',sum(int(n) for _,n,_ in rows),'draws, zero white runs.')
