"""R4. Measure primary stroke baselines in the two registered US reference frames."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import sys
import json
import csv

import numpy as np
from build_ps1_layout import name
from cached_text import CHARS, extract
from native_items import descriptor, graphics, Native
from ps1_reference_cells import trace
from ps1_trials import read
from test_origins import modules
from test_ps1_layout import Frame
from test_recovery import packet

R3 = 'b2512b83b5200a68e68fd8849abe7a6f7242b8df4990bdc0e58b953cd349e56d'
VIEWS = [
    ('equipment',289,344,'Made out of mythril silver.'),
    ('equipment',83,264,'Mythril Mail'),
    ('equipment',83,216,'Silver Swallow'),
    ('party',291,222,'Miki'),
    ('party',275,138,'Kid'),
]


def source(key):
    # Exact de-duplication and registration used for the R3 measurements.
    rgb=read(key,None)
    x=np.r_[True,(rgb[:,1:]!=rgb[:,:-1]).any(axis=(0,2))]
    y=np.r_[True,(rgb[1:]!=rgb[:-1]).any(axis=(1,2))]
    y[:5]=True
    y[468:]=True
    assert x.sum()==512 and y.sum()==449
    return rgb[y][:448,x]


def coverage(g,draws):
    out=np.zeros(((len(g)+1)//2,g.shape[1]))
    for gain,indices in draws:
        ink=g[indices]*gain/128
        out[:len(indices)]=np.where(ink,ink,out[:len(indices)])
    return out


def baseline(v,level):
    return int(np.flatnonzero(v.max(axis=1)>=level)[-1])


def trials(records,path):
    # Use one copy of each letter in slot 35. Keep party and equipped labels
    # out of the fit. Repeated letters are useful consistency checks only.
    unique={}
    for c,g,_,_ in records[0]:
        if c.isalpha() and c not in 'gjpqyQ':
            unique.setdefault(c,g)
    scores=[]
    for phase in (0,1):
        for gain in range(64,128):
            errors=[]
            ends=[]
            for g in unique.values():
                shape=np.pad(g,((0,len(g)%2),(0,0))).reshape(-1,2,g.shape[1]).mean(axis=1)
                test=coverage(g,[(gain,list(range(1-phase,len(g),2))),
                                 (128,list(range(phase,len(g),2)))])
                delta=test-shape
                errors.append((abs(delta).sum()+.2*abs(np.diff(delta,axis=1)).sum())/shape.sum())
                ends.append([baseline(test,t) for t in range(136,177,4)])
            spread=np.ptp(ends,axis=0).mean()
            scores.append((phase,gain,float(spread),round(float(np.mean(errors)),8)))
    with path.open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['primary_phase','secondary_gain','mean_baseline_range','tone_edge_loss'])
        w.writerows(scores)
    best=min(scores,key=lambda x:x[2:])
    print('128 row and intensity combinations on',len(unique),'distinct non-descending letters')
    print('Best phase and gain',best[:2],'mean baseline range and tone/edge loss',best[2:])
    assert best[:2]==(1,64)


def measure(old,new,out):
    assert sha256(old).hexdigest()==R3
    prior,newer=modules(old),modules(new)
    gfx=graphics(new)
    assert gfx==graphics(old)
    g=gfx[0x8d3c:]
    frames=[Frame(d[0],b'',3,0,0,0) for d in (prior,newer)]
    grids={k:source(k) for k in ('party','equipment')}
    results,records=[],[]
    out.mkdir(exist_ok=True)
    for key,img in grids.items():
        (out/(key+'.rgb')).write_bytes(img.tobytes())
    for key,x,y,label in VIEWS:
        for f in frames:
            f.mode=3 if key=='equipment' else 0
        start=x
        cells,observations=[],[]
        for c in label:
            if c==' ':
                x+=4
                continue
            desc=descriptor(g,CHARS[c])
            dx,dy,uv,pal,w,h,page=desc
            cmd=packet(desc,x-1,y-4,True)[0]
            xx,yy=x+dx,y+dy
            top=[(f.draw([cmd])[0][1]>>16)*2+4 for f in frames]
            assert top[0]==top[1]
            ink=grids[key][yy:yy+h,xx:xx+w].mean(axis=2)
            if label=='Mythril Mail' and c=='y':
                # Same texture cell. Avoid the old rule crossing its tail.
                ink=grids[key][344:364,387:395].mean(axis=2)
            ink=np.where(ink>=88,ink,0)
            draws=[trace(f,cmd) for f in frames]
            assert draws[1]==[[64,list(range(0,h,2))],[128,list(range(1,h,2))]]
            cells.append([c,xx,yy,w,h,top[1],*draws])
            observations.append((c,ink,*[coverage(ink,d) for d in draws]))
            x+=w+1+dx
        if label.startswith('Made'):
            cmds,_=Native(newer[3],b'',3,0,0,0).trace(gfx,extract(new)[3],35)
            assert len(cmds)==len(cells)==23
            for cmd,(_,px,py,w,h,*_) in zip(cmds,cells):
                assert (cmd[1]&65535,cmd[1]>>16,cmd[3]-cmd[1],(cmd[5]-cmd[1])>>16)==(px-1,py-4,w,h)
        results.append(dict(grid=key,x=start,y=y,label=label,cells=cells))
        records.append(observations)
    m=[g for row in records for c,g,*_ in row if c=='M']
    assert len(m)==4 and all(np.array_equal(sample,m[0]) for sample in m)
    trials(records,out/'trials.csv')
    with (out/'alignment.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['label','index','character','level','R3_end','R4_end'])
        for label,row in zip(results,records):
            visible=[(j,c,a,b) for j,(c,_,a,b) in enumerate(row)
                     if c.isalpha() and c not in 'gjpqyQ']
            spans=[]
            for level in range(136,177,4):
                ends=[]
                for j,c,a,b in visible:
                    result=(baseline(a,level),baseline(b,level))
                    ends.append(result)
                    writer.writerow([label['label'],j,c,level,*result])
                spans.append(np.ptp(ends,axis=0).tolist())
            assert all(b==0 for a,b in spans)
            print(label['label'],len(visible),'body letters, R3/R4 spread at 11 levels',dict(Counter(map(tuple,spans))))
    print('Endpoints index bright rows from zero. Descenders and punctuation excluded only from baseline spread.')
    print('Registered reference projections only. No live scanout.')
    (out/'cells.json').write_text(json.dumps(results))


if __name__=='__main__':
    old,new,out=map(Path,sys.argv[1:])
    measure(old.read_bytes(),(new/(name(False)+'1.bps')).read_bytes(),out)
