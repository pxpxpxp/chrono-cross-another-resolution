"""Bound the R4 converter and count host instructions. These are not frame timings."""
from pathlib import Path
import sys
from hashlib import sha256
from build_ps1_layout import BASE, ENTRY, DETAIL, name
from build_menu_type import CHECK_LOAD, load_t3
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
    assert sha256(prior).hexdigest()=='b2512b83b5200a68e68fd8849abe7a6f7242b8df4990bdc0e58b953cd349e56d'
    old,_,_,oldcode = modules(prior)
    new,_,_,newcode = modules(out)
    assert graphics(prior)==graphics(out)
    assert oldcode[CHECK_LOAD:CHECK_LOAD+8]==load_t3(sum(old))
    assert newcode==oldcode[:CHECK_LOAD]+load_t3(sum(new))+oldcode[CHECK_LOAD+8:]
    print('Graphics unchanged. Overlay changed only to load the new main checksum.')
    diffs = {i+BASE for i,(a,b) in enumerate(zip(old,new)) if a!=b}
    assert diffs and all(DETAIL<=p<0x8018a574 or ENTRY<=p<0x8018b200 for p in diffs)
    assert old[0x374:0x800]==new[0x374:0x800]
    # The helper has four relative branches into emit. Check their
    # destinations as well as all of the non-relocated bytes.
    relocs=(0x2bc,0x2c8,0x2d8,0x2e4)
    assert {p-BASE for p in diffs if p<ENTRY}==set(relocs)
    def destination(image,pc):
        return pc+4+4*int.from_bytes(image[pc:pc+2],'little',signed=True)
    for image in (old,new):
        assert len({destination(image,pc) for pc in relocs})==1
    s,t=destination(old,relocs[0]),destination(new,relocs[0])
    assert BASE+t==0x8018b18c and s-t==4 and old[s:s+28]==new[t:t+28]
    print('Four clearance branches follow the relocated emit block.')
    print('Suspended and allocation-failure paths unchanged.')
    bank = extract(prior)[3]
    for slot in (32,35):
        for label,main,code in [('R3',old,oldcode),('R4',new,newcode)]:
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
