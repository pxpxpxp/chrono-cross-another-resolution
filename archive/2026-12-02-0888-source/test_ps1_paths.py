"""Bound the R3 converter and count host instructions. These are not frame timings."""
from pathlib import Path
import sys
from hashlib import sha256
from build_ps1_layout import BASE, ENTRY, DETAIL, name
from cached_text import extract
from native_items import Native, graphics
from test_origins import modules
from test_ps1_layout import Frame, xy


class Count(Frame):
    def start(self,regs,memory):
        self.steps = 0
        self.pcset = set()
        return super().start(regs,memory)

    def observe(self,pc,r,m):
        self.steps += 1
        self.pcset.add(pc)
        return super().observe(pc,r,m)


def check(prior, out):
    assert sha256(prior).hexdigest()=='8be4c0b9eca95e79649bc4d68f258c07a4fe0a204f06200de9c4e02bbd525f03'
    old,_,_,oldcode = modules(prior)
    new,_,_,newcode = modules(out)
    assert graphics(prior)==graphics(out)
    diffs = {i+BASE for i,(a,b) in enumerate(zip(old,new)) if a!=b}
    assert diffs and all(DETAIL<=p<0x8018a574 or ENTRY<=p<0x8018b200 for p in diffs)
    assert old[0x374:0x800]==new[0x374:0x800]
    print('Only the two converter ranges differ in the main module. Suspended and allocation-failure paths unchanged.')
    bank = extract(prior)[3]
    for slot in (32,35):
        for label,main,code in [('R2',old,oldcode),('R3',new,newcode)]:
            cmds,_ = Native(code,b'',3,0,0,0).trace(graphics(prior),bank,slot)
            f = Count(main,b'',3,0,0,0)
            draws = f.draw(cmds)
            assert 0x8018b508 in f.pcset
            print('Slot',slot,label,len(cmds),'inputs,',len(draws),'quads,',f.steps-1,'host instruction steps')
    letter = (0x64808080,xy(82,260),0x2c20173a,xy(10,15))
    tag = (0xe1000008,)
    f = Count(new,b'',3,0,0,0)
    for n in (819,820):
        packets=f.draw([tag]+[letter]*n)
        assert len(packets)==1+n*(2 if n==819 else 1)
        assert all((p[1]>>16)==128 for p in packets[1:])
        print('Synthetic name-band input',n,'letters,',len(packets)-1,'quads,',f.steps-1,'host instruction steps')
    print('Timing, GPU work and field return still require live tests.')


if __name__=='__main__':
    old,new=map(Path,sys.argv[1:])
    check(old.read_bytes(),(new/(name(False)+'1.bps')).read_bytes())
