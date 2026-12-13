"""R11 differential host checks. No private pixels in the project."""
from pathlib import Path
from hashlib import sha256
from random import Random
import sys

from ps1_symbols import install, STEM, modules
from test_ps1_layout import test_renderer, Frame, xy
from test_ps1_paths import Count
from test_ps1_samples import exercise
from test_ps1_stride import LineTrace, extract
from test_ps1_grid import (verify, sweep, run_grid, SUJI, symbol, full_height, WHITE,
                           PINK, reference_grid, diagnostic, VIDEO)
from test_ps1_grid import read_symbol, both, table, extent, mask
import verify_r11


def examples(old,new,code,gfx,ink,out):
    records = []
    for delta in (0,-2,4):
        q = run_grid(code,gfx,level=max(delta,0),natural=1-min(delta,0))
        assert both(old,q.commands)==both(new,q.commands)
        req = [v for v in q.requests if v[3]==SUJI]
        raw = [symbol(gfx,v) for v in req]
        before,after = both(old,raw),both(new,raw)
        for r,c,a,b in zip(req,raw,before,after,strict=True):
            assert b==full_height(r,a)
            src,active,actual = [read_symbol(ink,z) for z in (c,a,b)]
            assert ((src[2]==actual[2]).all() and
                    (actual[2]==read_symbol(ink,b,0)[2]).all())
            x,y,end,bot = extent([actual],112)
            records.append((delta,r[4],len(mask([src],112)),len(mask([active],112)),
                            len(mask([actual],112)),x,y,end,bot,x*1.25,y+8,end*1.25,bot+8))
    table(out/'ps1-r11-examples.csv','delta id nativeInk r10Ink r11Ink x y end bottom '
          'x640 y240 end640 bottom240',records)
    print('Tablet ×5, −2 and +4 chart commands matched R11 in modes 2 and 7')


def indexed(p,old,new,code,gfx,versions='R10/R11'):
    bank = extract(p)
    for mode in (3,4):
        n,draws = 0,0
        steps = [0,0]
        for slot in range(1,(len(bank[mode][1])-1)//3):
            q = LineTrace(code,b'',mode,0,0,0)
            q.lines = []
            cmds,_ = q.trace(gfx,bank[mode],slot)
            if not cmds:
                continue
            n += 1
            draws += len(cmds)
            result = []
            for i,main in enumerate((old,new)):
                frame = Count(main,b'',mode,0,0,0)
                result.append(frame.draw(cmds))
                steps[i] += frame.steps-1
            assert result[0]==result[1],(mode,slot)
        print('Mode',mode,n,'indexed entries',draws,'commands unchanged. Host steps',versions,steps)


def restrict(old,new,code,gfx):
    # Check the selected and unselected shades in all modes, masks and windows.
    q = run_grid(code,gfx,level=3)
    requests = [r for r in q.requests if r[3]==SUJI]
    raw = [symbol(gfx,r) for r in requests]
    cases = 0
    for mode in range(9):
        a,b = [Frame(m,b'',mode,0,0,0) for m in (old,new)]
        for value in (PINK,WHITE,0x808080,0,0x90908f,0x7a6aa4,0x484848,0xffffff):
            for flag in ((),(0xe6000002,),(0xe2000001,),(0xe6000002,0xe6000000)):
                cmds = [(0x2c000000|value,*s[1:]) for s in raw]
                stream = [flag+sum(cmds,())]
                base = a.draw(stream)
                if mode in (2,7) and value in (WHITE,PINK) and len(flag)!=1:
                    base[len(flag):] = [full_height(r,c) for r,c in zip(requests,base[len(flag):],strict=True)]
                assert b.draw(stream)==base
                cases += 1
    print(cases,'mode, color, mask, reset and texture-window streams passed')
    a,b = [Frame(m,b'',2,0,0,0) for m in (old,new)]
    # The sprite path must remain unchanged. SDK primitive choice is still unconfirmed.
    seq = [(0xe100000d,)]
    for c in raw:
        seq.append((0x64909090,c[1],c[2],c[7]-c[1]))
    assert a.draw(seq)==b.draw(seq)
    # With no space for doubling, retry still preserves each recovered slot symbol.
    cell = (0x64808080,xy(30,46),0x2c20173a,xy(10,15))
    stream = raw+[(0xe1000008,)]+[cell]*825
    before,after = a.draw(stream),b.draw(stream)
    assert len(before)==len(after)==len(stream)
    assert after[len(raw):]==before[len(raw):]
    assert after[:len(raw)]==[full_height(r,c) for r,c in zip(requests,before)]
    print('Sprite bypass and',len(stream),'packet capacity retry passed')


def mixed(old,new):
    rng = Random(1100888)
    a,b = [Frame(m,b'',2,0,0,0) for m in (old,new)]
    n = 0
    for _ in range(128):
        node = []
        for j in range(24):
            op = rng.choice([0,1,2,0xe1,0xe2,0xe3,0xe4,0xe5,0xe6]+list(range(32,128)))
            length = 1+2*(op==2)
            if 32<=op<64:
                length += (3+int(bool(op&8)))*(1+int(bool(op&4))+int(bool(op&16)))-int(bool(op&16))
            if 64<=op<96:
                length += 2+int(bool(op&16))
            if 96<=op<128:
                length += 1+int(bool(op&4))+int(not op&24)
            node.append(op<<24|rng.getrandbits(24))
            node.extend(rng.getrandbits(32) for i in range(1,length))
            if 64<=op<96 and op&8:
                node.append(0x50005000)
            n += 1
        stream = [tuple(node[:]),()]
        assert a.draw(stream)==b.draw(stream)
    print(n,'seeded mixed control, line, sprite and polygon commands identical')


if __name__=='__main__':
    r2,r9,r10,r11,video,out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    stock,old,code,gfx,ink = verify(r2,r9,r10)
    new = install(old)
    for d in (1,2):
        p = (r11/STEM.format(11,d)).read_bytes()
        assert sha256(p).hexdigest()==verify_r11.DISCS[d][1] and modules(p)[0]==new
    changes = [i for i,(a,b) in enumerate(zip(old,new,strict=True)) if a!=b]
    assert all(0x2b4<=i<0x374 or 0x800<=i<0x1000 for i in changes)
    print(len(changes),'differing main bytes inside existing renderer and helper only')
    test_renderer(new,gfx)
    exercise(new,gfx)
    mixed(old,new)
    restrict(old,new,code,gfx)
    examples(old,new,code,gfx,ink,out)
    sweep(old,code,gfx,ink,out,install)
    ref = reference_grid(stock,old,code,gfx,ink,video,out)
    diagnostic(*ref,old,code,gfx,ink,out)
    indexed(p,old,new,code,gfx)
    print('PASS R11 host comparisons. No live R11 capture, emulator timing or hardware.')
