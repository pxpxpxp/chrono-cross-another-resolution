"""Private measurement arrays for ps1_tablet_chart.cjs. Never commit the JSON."""
import json
from pathlib import Path
import sys
import numpy as np
from test_ps1_tablet import sample,fields,load_pair,grid_at,VIDEO,sha256,Frame,pieces,packet
from test_ps1_tablet_disc import modules,STEM,verify_r10,position


def plot(main,code,gfx,ink):
    frame = Frame(main,b'',2,0,0,0)
    cells = fields(sample(code,gfx),frame,ink)
    grid = np.zeros((224,512))
    def add(cell):
        x,y,m = cell
        a = grid[y:y+len(m),x:x+m.shape[1]]
        np.maximum(a,m,out=a)
    for _,d in pieces(gfx,54):
        for cmd in frame.draw(packet(d,253,332,True)):
            add(ink.art(cmd))
    for key,(_,active) in cells.items():
        if key not in ('Tablet','count'):
            for cell in active:
                add(cell)
    return grid[166:210,253:489].astype(int).tolist()


if __name__=='__main__':
    r2,r9,r10,video,out = map(Path,sys.argv[1:])
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    _,main,code,gfx,ink = load_pair(r2,r9)
    data = [grid_at(video,45.5)[332:420,253:489].mean(2).astype(int).tolist(),
            plot(main,code,gfx,ink)]
    p = (r10/STEM.format(10,1)).read_bytes()
    assert sha256(p).hexdigest()==verify_r10.DISCS[1][1]
    new = modules(p)[3]
    assert new==position(code)
    data.append(plot(main,new,gfx,ink))
    out.write_text(json.dumps(data))
