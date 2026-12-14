"""Run both versions through the PS1 instruction stepper, including delay slots."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

from cached_text import extract
from native_items import graphics, graphics_quads
from ps1_indent22 import STEM, modules, update
from test_native_items import select
from test_ps1_layout import Frame
from test_ps1_margins import panel, box, area, union
from test_ps1_preflight18 import write
from test_ps1_stride import LineTrace
from verify_r21 import DISCS


def common(before,after):
    for d in (1,2):
        a,b = [(p/STEM.format(r,d)).read_bytes() for p,r in ((before,21),(after,22))]
        assert sha256(a).hexdigest()==DISCS[d][1]
        old,new = modules(a),modules(b)
        assert old[:3]==new[:3] and update(old[3])[0]==new[3]
        data = (old,new,graphics(b),extract(b))
        assert data[2:]==(graphics(a),extract(a))
        if d==1:
            both = data
        assert data==both
    return both


def check(before,after,out):
    old,new,gfx,banks = common(before,after)
    ledger = []
    for mode,menu in ((3,'Equipment'),(4,'Items')):
        rec,offsets = banks[mode]
        prior,active = [LineTrace(p[3],b'',mode,0,0,0) for p in (old,new)]
        converter = Frame(new[0],b'',mode,0,0,0)
        edges = list(map(box,converter.draw(panel(gfx,new[3],mode))))
        left,right = (256,486) if mode==3 else (241,491)
        stats = Counter()
        for slot in range((len(offsets)-1)//3):
            prior.lines,active.lines = [],[]
            raw,controls = prior.trace(gfx,banks[mode],slot)
            revised,buttons = active.trace(gfx,banks[mode],slot)
            assert prior.lines==active.lines and buttons==controls and len(raw)==len(revised)
            if mode==4:
                packets,calls,requests=select(new,gfx,banks[mode],slot,row=slot%15)
                assert packets==revised and active.calls==calls and requests[1:]==buttons
            if not raw:
                continue
            converted = converter.draw(revised)
            assert len(converted)==2*len(revised)
            icons=[box(v) for c in buttons for v in converter.draw(list(graphics_quads(gfx,c)))]
            rows=defaultdict(list)
            for j,n in enumerate(active.lines):
                a,b=raw[j],revised[j]
                delta=0
                if mode==4 and slot==6:
                    delta=4
                    if n==2:
                        # Derive cumulative space savings from the old word boundaries.
                        if rows[n] and (a[1]&65535)-rows[n][-1][0][2]==5:
                            stats['narrow']+=1
                        delta-=stats['narrow']
                if mode==4 and slot==51 and n==0:
                    delta=-25
                assert a[::2]==b[::2] and tuple(v+delta for v in a[1::2])==b[1::2], (mode,slot,n,j,delta,a[1],b[1])
                cell=union(list(map(box,converted[2*j:2*j+2])))
                assert cell[0]==b[1]&65535 and cell[2]==b[3]&65535
                assert not any(area(cell,obstacle) for obstacle in edges+icons)
                rows[n].append(((a[1]&65535,0,a[3]&65535,0),cell))
                stats['cells']+=1
            last=None
            for n,line in sorted(rows.items()):
                a,b=zip(*line)
                x,y,end,bottom=union(b)
                assert left<x and end<right and (last is None or y-last>=2)
                last=bottom
                gaps=[v[0]-u[2] for u,v in zip(b,b[1:])]
                assert set(gaps)<={1,4,5}
                if mode==4 and slot==6 and n==2:
                    assert gaps.count(4)==5 and (x,end)==(246,488)
                else:
                    assert 4 not in gaps
                ledger.append((menu,slot,n+1,a[0][0],a[-1][2],x,end,y,bottom,x-left,right-end))
                stats['lines']+=1
                stats['pairs']+=len(gaps)
        assert stats['narrow']==(5 if mode==4 else 0)
        print(menu,dict(stats),'no text cell intersects a panel edge or button')
    changed=[r[:3] for r in ledger if r[3:5]!=r[5:7]]
    assert len(ledger)==586 and changed==[('Items',6,k) for k in (1,2,3)]+[('Items',51,1)]
    print('Both disc pairs agree. Changed rows',changed)
    write(out/'ps1-r22-layout.csv','menu slot line x21 end21 x22 end22 y22 bottom22 left_gap right_gap',ledger)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    check(*map(Path,sys.argv[1:]))
