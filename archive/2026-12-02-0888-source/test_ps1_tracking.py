"""Compare the R4 and R5 XY and UV of every indexed Equipment and Items draw."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import csv
import sys

from native_items import descriptor, graphics
from cached_text import BY_ID, CHARS, extract
from test_ps1_stride import LineTrace
from test_ps1_layout import Frame
from test_origins import modules
from ps1_tracking import R4, STEM, adjust


def trace(old,new,csvpath):
    for d in (1,2):
        a,b=[(p/STEM.format(r,d)).read_bytes() for p,r in ((old,4),(new,5))]
        assert sha256(a).hexdigest()==R4[d]
        before,after=modules(a),modules(b)
        assert before[:3]==after[:3] and adjust(before[3])==after[3]
        gfx,bank=graphics(b),extract(b)
        assert graphics(a)==gfx and extract(a)==bank
        if d==1:
            first=(before,after,gfx,bank)
        else:
            assert first==(before,after,gfx,bank)
    print('Identical glyph data, banks and converters. Both US discs have the same revised overlay.')
    directory={descriptor(gfx[0x8d3c:],i)[2]:BY_ID.get(i,'?') for i in range(1,85)}
    assert descriptor(gfx[0x8d3c:],CHARS['t'])[0]==-1
    log=[]
    for mode,screen,bound in ((3,'Equipment',486),(4,'Items',501)):
        qs=[LineTrace(x[3],b'',mode,0,0,0) for x in (before,after)]
        f=Frame(after[0],b'',mode,0,0,0)
        metrics=Counter()
        pairs=Counter()
        widths=[]
        for i in range(1,(len(bank[mode][1])-1)//3):
            for q in qs:
                q.lines=[]
            (prior,buttons),(now,icons)=[q.trace(gfx,bank[mode],i) for q in qs]
            assert buttons==icons and qs[0].calls==qs[1].calls and qs[0].lines==qs[1].lines
            assert len(prior)==len(now)==len(qs[1].lines)
            if not now:
                continue
            metrics['slots']+=1
            out=f.draw(now)
            assert len(out)==2*len(now)
            metrics['commands']+=len(now)
            boxes=[]
            for line in range(3):
                offset=0
                prev=None
                coords=[]
                for j,k in enumerate(qs[1].lines):
                    if k!=line:
                        continue
                    p,n=prior[j],now[j]
                    c=directory.get(n[2]&65535,'?')
                    offset+=int(c=='t')
                    assert p[::2]==n[::2] and all(v+offset==w for v,w in zip(p[1::2],n[1::2]))
                    a,z=out[j*2:j*2+2]
                    x,r=n[1]&65535,n[3]&65535
                    assert all(tuple(v&65535 for v in cmd[1::2])==(x,r,x,r) for cmd in (a,z))
                    assert r<=bound
                    boxes.append((line,x,a[1]>>16,r,max(a[5],z[5])>>16))
                    coords.append((p[3]&65535,r))
                    if prev:
                        left,edge,end=prev
                        gap=(p[1]&65535)-edge
                        revised=x-end
                        metrics['boundaries']+=1
                        assert gap in (0,1,4,5)
                        assert revised==gap+int(c=='t') and revised in (1,5)
                        assert (gap in (0,4))==(c=='t')
                        if gap==0:
                            assert left.isalpha()
                            pairs[left+c]+=1
                        if gap<4 and 'M' in (left,c):
                            metrics['M_pairs']+=1
                            assert gap==revised==1
                        metrics['R4_no_gap']+=int(gap==0)
                        metrics['R5_no_gap']+=int(revised==0)
                        metrics['R4_short_space']+=int(gap==4)
                    prev=(c,p[3]&65535,r)
                if coords:
                    u,v=coords[-1]
                    widths.append((u,v,offset))
                    log.append((screen,i,line+1,len(coords),u,v,offset,bound-v))
            for line in range(2):
                ends=[b[4] for b in boxes if b[0]==line]
                starts=[b[2] for b in boxes if b[0]==line+1]
                if starts and ends:
                    assert min(starts)-max(ends)>=2
        print(screen,len(widths),'nonempty lines',dict(metrics))
        print(screen,'tight pairs',dict(sorted(pairs.items())))
        print(screen,'max right edge exclusive R4/R5, max growth',*[max(t) for t in zip(*widths)],
              'minimum remaining columns',bound-max(w[1] for w in widths))
        assert (len(widths),metrics['commands'],metrics['R4_no_gap'])=={3:(405,7004,467),4:(181,4005,199)}[mode]
    with csvpath.open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['mode','slot','line','draws','end_R4','end_R5','growth','remaining_to_bound'])
        w.writerows(log)
    print('Coordinates and box gaps only. Blank slots excluded. No live rendering or button texture test.')


if __name__=='__main__':
    trace(*map(Path,sys.argv[1:]))
