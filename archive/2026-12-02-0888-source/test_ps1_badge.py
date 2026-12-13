"""R12 USFO 96 registration, single-sample placement and neighboring ink."""
from pathlib import Path
import json
import sys

import numpy as np
from test_ps1_grid import (run_grid, VIDEO, sha256, fit, grid_at, table, extent, gaps,
                           load_pair, symbol, SUJI, read_symbol, texture, PINK, WHITE)
from test_ps1_allocate import (ListTrace, USE, ALLOC, rows, single, both, digits, vertical)
from test_ps1_tablet import sample
from test_ps1_badge_streams import inputs, even


def images(ink,cmds):
    # Neutral backdrop for transparency. Keep actual R,G,B modulation for each quad.
    x0,y0 = cmds[0][1]&65535,cmds[0][1]>>16
    out = np.full((10,64,3),[32,44,61],dtype=int)
    for c in cmds:
        x,y,a = ink.quad((0x2c808080,*c[1:]))
        h,w = a.shape
        v,u = c[2]>>8&255,c[2]&255
        src = ink.page[v:v+2*h:2,u:u+w]
        gain = np.array([c[0]>>k&255 for k in (0,8,16)])
        dest = out[y-y0+1:y-y0+1+h,x-x0+2:x-x0+2+w]
        dest[src!=0] = (np.minimum(31,ink.palette*gain//128)*8)[src[src!=0]]
    return out.tolist()


def controls(c,gfx):
    items = [('A',1,1),('B',2,1),('@Tablet',3,1),('Fireball',4,1)]
    alloc = ListTrace(c,b'',2,0,0,0).capture(gfx,ALLOC,items)
    return [rows(sample(c,gfx))[0],rows(alloc)[2],rows(run_grid(c,gfx))[0]]


def register(stock,old,new,code,gfx,ink,video,out):
    records,panels = [],[]
    orig = controls(stock,gfx)
    current = controls(code,gfx)
    for i,name in enumerate(('Use','Allocate','Assigned')):
        sec = 45.5 if i==0 else 47
        img = grid_at(video,sec)
        channel = img[:,:,0]*1.0/152 if i==0 else img.mean(2)/140
        src = [ink.quad((0x2c808080,*c[1:])) for c in orig[i]]
        x,y,a = src[0]
        assert (x,y)==[(335,47),(335,95),(80,301)][i]
        score = fit(src[:1],channel*112)
        assert score[2:]==(0,0) and score[0]>.96
        grid = a[8:13,3:8]
        assert grid.shape==(5,5) and ((grid>0)&(grid<.75*a.max())).sum(axis=1).tolist()==[2,2,1,2,2]
        cmds = current[i]
        before,after = [both(m,cmds) for m in (old,new)]
        assert [even(before[0]),*before[1:]]==after
        cells = [single(m,ink,cmds) for m in (old,new)]
        l,t,r,b = extent(cells[1][:1],1)
        assert (l,t,r,b)==(x-1,y//2,x+15,y//2+8)==extent(cells[0][:1],1)
        assert extent(cells[1],1)[2]==extent(src,1)[2]
        for j,row in enumerate(cells):
            c = row[0][2]
            assert np.array_equal(c[4:7,3:8]<.75*c.max(),
                                  [[0,1,0,1,0],[0,1,0,1,0],[0,0,0,0,0]] if not j else
                                  [[1,0,0,0,1],[0,0,1,0,0],[1,0,0,0,1]])
        records.append((name,sec,*score,x,y,l,t,r,b,l*1.25,t+8,r*1.25,b+8,
                        *(gaps(z,1)[0] for z in cells),extent(cells[1],1)[2]))
        panels.append(dict(archive=img[y-2:y+18,x-2:x+62].tolist(),
                           prior=images(ink,before),candidate=images(ink,after)))
    table(out/'ps1-r12-badge.csv','scene seconds dice best dx dy stockX stockY x y end bottom '
          'x640 y240 end640 bottom240 r11GapToT r12GapToT nameEnd',records)
    (out/'private-badge.json').write_text(json.dumps(panels))
    print('Archived 480i x1 matches',[(q[0],q[2]) for q in records],
          'R11/R12 cross counts by row 2/2/0 to 2/1/2. No pen, packet count or name changes.')


def lists(old,new,code,gfx,ink,out):
    ledger = []
    for route,path,skip,auto in [('Use',USE,0,0),('Scrolled',ALLOC,2,0),('Manual',ALLOC,0,0),
                                  ('Auto',ALLOC,0,1),('Assigned',None,0,0)]:
        start = 2 if path==ALLOC and not skip else 0
        for sel in range(11):
            items = [('@'+('Tablet','Medicine','Antidote','Panacea','Ointment')[i%5],
                      i+1,(11*sel+i)%100) for i in range(11)]
            if path:
                q = ListTrace(code,b'',2,0,0,0).capture(gfx,path,items,sel,auto,skip)
            else:
                q = run_grid(code,gfx,items,selected=sel,level=3)
            prev = None
            assert len(q.rows)==11
            for i,(row,cmds) in enumerate(zip(q.rows,rows(q),strict=True)):
                _,x,y,gain,_ = row
                assert gain==(PINK if sel==i else WHITE)
                before,after = [both(m,cmds) for m in (old,new)]
                if i<start:
                    assert before==after
                    prev = single(new,ink,cmds)
                    continue
                assert [even(before[0]),*before[1:]]==after
                cells = single(new,ink,cmds)
                if path:
                    qty = digits(q,gfx,y)
                    suffix = single(new,ink,qty)
                else:
                    qty = [symbol(gfx,r) for r in q.requests if r[0]==i and r[3]==SUJI]
                    suffix = [read_symbol(ink,c) for c in both(new,qty)]
                assert qty and both(old,qty)==both(new,qty)
                line = cells+suffix
                l,t,r,b = extent(line,1)
                badge = gaps(cells[:2],1)[0]
                above = vertical(prev,line,112) if prev else ''
                distance = extent(suffix,1)[0]-extent(cells,1)[2]
                assert l>=0 and r<=512 and t>=0 and b<=224
                assert min(gaps(cells,1))>=1 and distance>=1 and (not prev or above>=1)
                ledger.append((route,sel,i,items[i][0][1:],items[i][2],x,y//2,badge,distance,above))
                prev = line
    assert len(ledger)==561
    table(out/'ps1-r12-rows.csv','route selection slot name count x y gapToName gapToSymbols above112',ledger)
    print(len(ledger),'synthetic rows, minimum gaps to name, right symbols, previous bright row',
          *[min(q[j] for q in ledger if q[j]!='') for j in (-3,-2,-1)])


if __name__=='__main__':
    r2,r9,r11,r12,video,out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    p,old,new,code,gfx = inputs(r11,r12)
    stock,_,_,g,ink = load_pair(r2,r9)
    assert gfx==g and texture(p)[2]==ink.archive
    register(stock,old,new,code,gfx,ink,video,out)
    lists(old,new,code,gfx,ink,out)
