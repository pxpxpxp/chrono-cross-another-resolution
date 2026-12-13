"""Check every Items coordinate against R2 480i and rank placements of the two changed blocks."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from cached_text import extract
from native_items import graphics
from ps1_tracking import STEM
from test_origins import modules
from test_ps1_layout import Frame
from test_ps1_margins import area, box, union, panel
from test_ps1_stride import LineTrace
from test_ps1_vertical import HASHES
import verify_r6


def sweep(old,new):
    for disc in (1,2):
        p=(old/f'Chrono_Cross_PS1_Layout_480i_R2_Disc{disc}.bps').read_bytes()
        q=(new/STEM.format(6,disc)).read_bytes()
        assert sha256(p).hexdigest()==HASHES[disc-1]
        assert sha256(q).hexdigest()==verify_r6.DISCS[disc][1]
        a,b,gfx,bank=modules(p),modules(q),graphics(p),extract(p)
        assert graphics(q)==gfx and extract(q)==bank
        if disc==1:
            common=(a,b,gfx,bank)
        else:
            assert common==(a,b,gfx,bank)
    assert panel(gfx,a[3],4)==panel(gfx,b[3],4)
    base,now=[LineTrace(v[3],b'',4,0,0,0) for v in (a,b)]
    frame=Frame(b[0],b'',4,0,0,0)
    border=sorted(set(map(box,frame.draw(panel(gfx,b[3],4)))))
    counts=Counter()
    for slot in range(65):
        base.lines,now.lines=[],[]
        src,icons=base.trace(gfx,bank[4],slot)
        dst,buttons=now.trace(gfx,bank[4],slot)
        assert icons==buttons and base.lines==now.lines
        assert len(base.calls)==len(now.calls) and len(src)==len(dst)
        for k,((x,y),(u,v)) in enumerate(zip(base.calls,now.calls)):
            assert y==v and u-x==(-4 if slot==6 else 25 if slot==51 and k==0 else 0)
        if not dst:
            continue
        out=frame.draw(dst)
        assert len(out)==len(dst)*2
        rects=[]
        for i,(p,q) in enumerate(zip(src,dst)):
            assert p[::2]==q[::2] and [v>>16 for v in p[1::2]]==[v>>16 for v in q[1::2]]
            r=union([box(z) for z in out[2*i:2*i+2]])
            counts[2*r[1]-(p[1]>>16)]+=1
            if slot==6 or (slot==51 and now.lines[i]==0):
                rects.append(r)
        if rects:
            # Exhaust all 512 integer left edges. Require full panel containment,
            # no intersecting border sprite and at least one column by both walls.
            left,_,right,_=union(rects)
            options=[]
            for x in range(512):
                dx=x-left
                l,r=x-241,491-right-dx
                if min(l,r)<1:
                    continue
                if any(area((u+dx,v,w+dx,z),wall) for u,v,w,z in rects for wall in border):
                    continue
                options.append((min(l,r),x,l,r))
            best=max(s[0] for s in options)
            winners=[s[1] for s in options if s[0]==best]
            assert winners==([242,243] if slot==6 else [291,292]) and left==min(winners)
            print('Slot',slot,'512 placements,',len(options),'clear, best balanced X',winners,'R6 uses',left)
    print('R6 top times two minus R2 raw top, in active 480i lines',dict(counts))
    assert sum(counts.values())==4005 and set(counts)<={-1,0}
    print('Both discs agree. Every Items Y and UV preserved before conversion. No live display timing measured.')


if __name__=='__main__':
    sweep(*map(Path,sys.argv[1:]))
