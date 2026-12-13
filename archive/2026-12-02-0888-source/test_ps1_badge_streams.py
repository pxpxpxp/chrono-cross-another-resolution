"""R12 cross-menu regression and eligibility checks on both pinned patches."""
from pathlib import Path
from hashlib import sha256
import sys

from ps1_badge import install, STEM, modules
from native_items import graphics
from test_ps1_symbols import test_renderer, exercise, mixed, restrict, indexed
from test_ps1_grid import run_grid, rows
from test_ps1_layout import xy, Frame
import verify_r11
import verify_r12


def check_cell(old,new,c):
    assert c[2]==0x2c2083b3 and c[8]==0x94c3 and c[4]>>16==8
    n = 0
    for mode in range(9):
        a,b = [Frame(m,b'',mode,0,0,0) for m in (old,new)]
        for rgb in (0x909090,0x7a6aa5,0,0x808080,0x484848,0x908080):
            cmd = (0x2c000000|rgb,*c[1:])
            for k,delta in ((0,0),(0,0x1000000),(0,0x2000000),(2,1),(2,0x400000),
                            (4,0x10000),(4,1),(5,1),(6,256),(7,1),(8,1)):
                q = list(cmd)
                q[k] ^= delta
                for state in ((),(0xe6000002,),(0xe2000001,),(0xe6000002,0xe6000000)):
                    stream = [state+tuple(q)]
                    prior = a.draw(stream)
                    expected = list(prior)
                    if not delta and len(state)!=1 and rgb not in (0x808080,0x484848):
                        expected[-1] = even(prior[-1])
                    assert b.draw(stream)==expected,(mode,rgb,k,delta,state)
                    n += 1
        for y in (300,301):
            for page,tag in ((8,c[2]),(8,c[2]+0x400000),(10,0x2c2883b3)):
                sprite = (0x64909090,xy(79,y),tag,xy(16,17))
                seq = [(0xe1000000|page,),sprite]
                want = a.draw(seq)
                if tag==c[2]:
                    want[1] = even(want[1])
                assert b.draw(seq)==want
                n += 1
    cell = (0x64808080,xy(30,46),0x2c20173a,xy(10,15))
    stream = [(0x2c808080,*c[1:]),(0xe1000008,)]+[cell]*825
    before,after = a.draw(stream),b.draw(stream)
    assert len(before)==len(after)==len(stream) and after[0]==even(before[0]) and after[1:]==before[1:]
    print(n,'badge, near-miss, state and sprite streams plus constrained retry passed')


def even(c):
    assert c[2]==0x2c2084b3 and c[8]==0x94c3 and c[5]>>16==(c[1]>>16)+8
    return tuple(v-256 if i in (2,4,6,8) else v for i,v in enumerate(c))


def inputs(r11,r12):
    pair = []
    for disc in (1,2):
        p,q = [(root/STEM.format(v,disc)).read_bytes() for root,v in ((r11,11),(r12,12))]
        assert sha256(p).hexdigest()==verify_r11.DISCS[disc][1]
        assert sha256(q).hexdigest()==verify_r12.DISCS[disc][1]
        old,_,_,code = modules(p)
        new = modules(q)[0]
        assert new==install(old)
        data = old,new,code,graphics(p)
        if pair:
            assert data==pair
        pair = data
    return p,*pair


if __name__=='__main__':
    p,old,new,code,gfx = inputs(*map(Path,sys.argv[1:]))
    check_cell(old,new,rows(run_grid(code,gfx))[0][0])
    test_renderer(new,gfx)
    exercise(new,gfx)
    mixed(old,new)
    restrict(old,new,code,gfx)
    indexed(p,old,new,code,gfx,'R11/R12')
    print('PASS R11/R12 host regressions. No runtime, throughput or menu-return measurement.')
