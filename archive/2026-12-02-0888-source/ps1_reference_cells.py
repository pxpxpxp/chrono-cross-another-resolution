"""Export coordinates and sample indices for private pixel measurements. No ROM data saved."""
import json
import sys
from pathlib import Path
from hashlib import sha256
from collections import Counter
import numpy as np

from build_ps1_layout import name
from cached_text import extract,CHARS
from native_items import graphics, descriptor
from ps1_trials import read, VIDEO
from test_origins import modules
from test_ps1_layout import Frame
from test_ps1_stride import LineTrace
from test_recovery import packet


def trace(frame,cmd):
    out = frame.draw([cmd])
    seq = []
    for c in out:
        n = (c[5]-c[1])>>16
        base = (c[2]>>8&255)-(cmd[2]>>8&255)
        extent = (c[6]-(c[2]&65535))//256
        indices = [base+(2*i*extent+n)//(n*2) for i in range(n)]
        assert min(indices)>=0 and max(indices)<(cmd[5]-cmd[1])>>16
        seq.append([c[0]&255,indices])
    return seq


def measure(r2,r3,video,out):
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    assert sha256(r2).hexdigest()=='8be4c0b9eca95e79649bc4d68f258c07a4fe0a204f06200de9c4e02bbd525f03'
    out.mkdir(exist_ok=True)
    a,b = modules(r2),modules(r3)
    gfx = graphics(r3)
    table = gfx[0x8d3c:]
    bank = extract(r3)[3]
    frames = [Frame(d[0],b'',3,0,0,0) for d in (a,b)]
    line = (8,24,0x1158,0x34f6,96,2,0x80d)
    assert [f.draw(packet(line,42,42,True))[0][0]&255 for f in frames]==[128,72]
    grids = {}
    for key in ('party','equipment'):
        rgb = read(key,video)
        # The two WebPs are nearest-expanded. Keep one copy of repeated
        # rows and columns. Retain the fixed top border for registration.
        x = np.r_[True,(rgb[:,1:]!=rgb[:,:-1]).any(axis=(0,2))]
        y = np.r_[True,(rgb[1:]!=rgb[:-1]).any(axis=(1,2))]
        y[:5],y[468:] = True,True
        assert x.sum()==512 and y.sum()==449
        grids[key] = rgb[y][:448,x]
    # This archived video uses a different crop and scaling. Samples here
    # are approximate, including around the descenders on the next line.
    rgb = read(55.2,video)
    grids['weapon'] = rgb[((np.arange(432)+0.5)*480/432).astype(int)[:,None],
                          ((np.arange(512)+0.5)*640/512).astype(int)]
    for k,g in grids.items():
        (out/(k+'.rgb')).write_bytes(g.tobytes())
    samples,all_m = [],[]
    for key,x,y,label in [('party',291,222,'Miki'),('party',275,138,'Kid'),
                          ('equipment',83,264,'Mythril Mail'),('equipment',83,216,'Silver Swallow'),
                          ('equipment',289,344,'Made out of mythril silver.')]:
        for f in frames:
            f.mode = 0 if key=='party' else 3
        start=x
        cells = []
        for char in label:
            if char==' ':
                x+=4
                continue
            desc = descriptor(table,CHARS[char])
            dx,dy,uv,pal,w,h,page = desc
            cmd = packet(desc,x-1,y-4,True)[0]
            px,py = x+dx,y+dy
            if char=='M':
                mask = grids[key][py:py+h,px:px+w].mean(axis=2)
                all_m.append(np.where(mask>=88,mask,0))
            y3 = (frames[1].draw([cmd])[0][1]>>16)*2+4
            cells.append([px,py,w,h,y3,*[trace(f,cmd) for f in frames]])
            x+=w+1+dx
        if label.startswith('Made'):
            q = LineTrace(b[3],b'',3,0,0,0)
            q.lines = []
            cmds,_ = q.trace(gfx,bank,35)
            assert len(cmds)==len(cells)
            for c,(px,py,w,h,*_) in zip(cmds,cells):
                assert (c[1]&65535,c[1]>>16,c[3]-c[1],(c[5]-c[1])>>16)==(px-1,py-4,w,h)
            print('Equipment slot 35 matches all',len(cells),'registered letter boxes')
        samples.append(dict(grid=key,x=start,y=y,label=label,cells=cells))
    assert samples[2]['cells'][0][4]==260 and samples[0]['cells'][0][4]==222
    print('Mythril Mail shifted two output rows up. Miki is fixed. Card rule modulation 128 to 72.')
    assert len(all_m)==4 and all(np.array_equal(all_m[0],m) for m in all_m)
    print('Four 10 by 15 M luminance masks match at threshold 88')
    for i,m in enumerate(samples[0]['cells'][0][-2:],2):
        print('R'+str(i),'M sampling by draw',m)
    inputs = []
    for bundle in (a,b):
        q = LineTrace(bundle[3],b'',3,0,0,0)
        q.lines = []
        cmds,_ = q.trace(gfx,bank,32)
        print('Equipment slot 32',q.calls,'glyphs by line',dict(Counter(q.lines)))
        inputs.append(cmds)
    assert len(inputs[0])==len(inputs[1])==51
    cells = []
    for c,d in zip(*inputs):
        assert c[::2]==d[::2] and c[1]&65535==d[1]&65535
        x,y,w,h = c[1]&65535,c[1]>>16,c[3]-c[1],(c[5]-c[1])>>16
        cells.append([x,y,w,h,d[1]>>16,trace(frames[0],c),trace(frames[1],d)])
    samples.append(dict(grid='weapon',x=288,y=340,label='Sea Swallow',cells=cells))
    (out/'rows.json').write_text(json.dumps(samples))
    print('All projections use emitted row spans with nearest rounding. Live rasterization pending.')


if __name__=='__main__':
    old,new,video,out = map(Path,sys.argv[1:])
    measure(old.read_bytes(),(new/(name(False)+'1.bps')).read_bytes(),video,out)
