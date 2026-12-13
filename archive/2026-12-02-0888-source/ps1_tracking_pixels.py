"""Compare the new pen positions with registered 480i glyph ink and both installed converters."""
from pathlib import Path
import sys
import json
import numpy as np
from collections import Counter

from cached_text import CHARS, extract
from native_items import Native, descriptor, graphics
from ps1_alignment import VIEWS, source, coverage
from ps1_reference_cells import trace
from ps1_tracking import STEM
from test_ps1_layout import Frame
from test_ps1_pen import Pen
from test_origins import modules


def pair_gap(a,b,cut):
    # A blank column on every shared row is a stricter check than checking for overlap.
    x,y,mask=a
    u,v,next_mask=b
    distances=[]
    for k in range(max(y,v),min(y+len(mask),v+len(next_mask))):
        l=np.flatnonzero(mask[k-y]>=cut)
        r=np.flatnonzero(next_mask[k-v]>=cut)
        if len(l) and len(r):
            distances.append(int(u+r[0]-x-l[-1]-1))
    return min(distances,default=None)


def measure(old,new,out):
    out.mkdir(exist_ok=True)
    patches=[(folder/STEM.format(rev,1)).read_bytes() for folder,rev in ((old,4),(new,5))]
    data=[modules(p) for p in patches]
    gfx=graphics(patches[0])
    assert gfx==graphics(patches[1])
    sources={k:source(k) for k in ('party','equipment')}
    for k,img in sources.items():
        (out/(k+'.rgb')).write_bytes(img.tobytes())
    stats=Counter()
    views=[]
    for key,x,y,label in VIEWS:
        mode=3 if key=='equipment' else 0
        band=[]
        for rev,patch,(main,_,_,code) in zip((4,5),patches,data):
            frame=Frame(main,b'',mode,0,0,0)
            if label.startswith('Made'):
                cmds,_=Native(code,b'',3,0,0,0).trace(gfx,extract(patch)[3],35)
            else:
                a=Pen(code,b'',mode,0,0,0)
                a.setup(gfx)
                text=''.join(chr(32+CHARS[c]) if c!=' ' else ' ' for c in label)
                raw=a.case(text,0x801d57c4)[2]
                cmds=[tuple(w if i%2==0 else w+x-1-32+((y-4-64)<<16) for i,w in enumerate(cmd)) for cmd in raw]
            assert len(cmds)==len(label.replace(' ',''))
            cells=[]
            last=None
            j=0
            for i,c in enumerate(label):
                if c==' ':
                    last=None
                    continue
                cmd=cmds[j]
                _,_,uv,_,w,h,_=descriptor(gfx[0x8d3c:],CHARS[c])
                assert (cmd[2]&65535)==uv
                left=(cmd[1]&65535)+1
                top=(frame.draw([cmd])[0][1]>>16)*2+4
                sx,sy=(left,(cmd[1]>>16)+4) if rev==4 else band[0][j][1:3]
                if label=='Mythril Mail' and c=='y':
                    sx,sy=387,344
                raw=sources[key][sy:sy+h,sx:sx+w].mean(axis=2)
                draws=trace(frame,cmd)
                mask=coverage(np.where(raw>=88,raw,0),draws)
                current=(left,top//2,mask)
                if last is not None and c.isalpha() and label[i-1].isalpha():
                    for t in (64,88,112,128,156):
                        gap=pair_gap(last,current,t)
                        stats[rev,t,'pairs']+=1
                        if gap is not None and gap<1:
                            assert rev==4 and c=='t'
                            stats[rev,t,'tight']+=1
                    if c=='t':
                        stats[rev,'examples']+=1
                        print('R'+str(rev),label[i-1:i+1],'minimum clear columns at cutoff 88',pair_gap(last,current,88))
                cells.append([c,sx,sy,w,h,left,top,draws])
                last=current
                j+=1
            band.append(cells)
        assert all(a[:5]==b[:5] and a[6:]==b[6:] for a,b in zip(*band))
        views.append(dict(grid=key,label=label,x=x,y=y,old=band[0],new=band[1]))
    for t in (64,88,112,128,156):
        assert stats[4,t,'pairs']==stats[5,t,'pairs']
        print('Cutoff',t,'same-word letter pairs',stats[4,t,'pairs'],'R4/R5 with contact',
              stats[4,t,'tight'],stats[5,t,'tight'])
    assert stats[4,88,'tight']==3 and stats[5,88,'tight']==0
    print('Two archived US frames. Ink approximation using R4 and R5 rendering commands. No live R5 frames.')
    (out/'tracking.json').write_text(json.dumps(views))


if __name__=='__main__':
    measure(*map(Path,sys.argv[1:]))
