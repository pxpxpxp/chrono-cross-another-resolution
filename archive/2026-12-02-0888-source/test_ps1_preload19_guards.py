"""Exercise R19's emitted instructions in isolation. Native CD calls are stubs."""
from hashlib import sha256
from itertools import product
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import iter_unpack
import sys

from ps1_preload19 import SYNC, RAW, HOOK, assemble, build
from ps1_margins import Sectors, Target, STEM
from verify_r19 import DISCS

POLL, READ, FINISH = 0x80044dd4, 0x80045ccc, 0x8004600c
BOOT, STACK = 0x800aa46c, 0x801fff00
BOUNDARY, MAGIC = 0xa05efffc, 0xa6a3a6c8
MIRROR, BUSY, STATE = 0xa0444894, 0x80087958, 0x80044898
FULL = (5113,923*2048,0x80480000,0)
PREFIX = (5113,736*2048,0x80480000,0)
TAIL = (5849,187*2048,0x805f0000,0)
MASK = 0xffffffff


def run(code, entry, args, mem, ra=BOOT):
    # Only the opcodes present in these three blocks. Delay loads by one
    # instruction, including loads used in branch and jump delay slots.
    regs = [0] + [0xba000000+i for i in range(1,32)]
    regs[4:8] = args
    regs[29], regs[31] = STACK, ra
    initial = regs.copy()
    calls, writes = [], []
    pc, following = entry, entry+4
    stop = HOOK+12 if entry==HOOK else ra
    pending = None
    queue = iter((2,1,0,0,0,0))
    for _ in range(180):
        if pc == stop:
            assert regs[16:24] == initial[16:24] and regs[28:31] == initial[28:31]
            assert regs[31] == stop and not pending
            return calls, writes
        if pc in (POLL, READ, FINISH):
            assert not pending
            calls.append((pc,tuple(regs[4:8])))
            if pc==READ and tuple(regs[4:8])==PREFIX:
                assert mem[BOUNDARY]==0
            # Clobber caller-saved registers so the reader must reload its args.
            regs[2:16] = [0xdeadbeef]*14
            regs[2] = next(queue) if pc==POLL else 7
            pc, following = regs[31], regs[31]+4
            continue
        word = code[pc]
        op, s, t, d = word>>26, word>>21&31, word>>16&31, word>>11&31
        a, b = regs[s], regs[t]
        u = word&65535
        n = (u^32768)-32768
        addr = (a+n)&MASK
        after = following+4
        write = load = None
        if word==0:
            pass
        elif op==0 and word&63==8:
            after = a
        elif op==0 and word&63 in (33,35):
            write = d, (a+b if word&63==33 else a-b)
        elif op in (2,3):
            after = ((pc+4)&0xf0000000) | ((word&0x3ffffff)<<2)
            if op==3:
                write = 31, pc+8
        elif op in (4,5,7):
            if {4:a==b, 5:a!=b, 7:0<a<0x80000000}[op]:
                after = pc+4+n*4
        elif op==9:
            write = t, addr
        elif op==13:
            write = t, a|u
        elif op==15:
            write = t, u<<16
        elif op==35:
            load = t, mem[addr]
        elif op==43:
            assert addr==BOUNDARY or STACK-48<=addr<=STACK+12
            mem[addr] = b
            if addr==BOUNDARY:
                writes.append((addr,b))
        else:
            raise AssertionError((hex(pc),hex(word)))
        for change in (pending,write):
            if change and change[0]:
                regs[change[0]] = change[1]&MASK
        pending = load
        pc, following = following, after
    raise AssertionError('Did not return')


def exercise(parts):
    code = {base+4*i:word for base,blob in parts.items()
            for i,(word,) in enumerate(iter_unpack('<I',blob))}
    count = 0
    for expanded, installed, busy, caller in product((False,True),(0,0xcace),(0,1),(BOOT,BOOT+4)):
        mem = {MIRROR:0 if expanded else 0x4343324d, STATE:installed, BUSY:busy, BOUNDARY:MAGIC}
        calls, writes = run(code,SYNC,(0,1,2,3),mem,caller)
        attempt = expanded and not installed and caller==BOOT
        assert writes == ([(BOUNDARY,0)] if attempt else [])
        assert [fn for fn,args in calls[:4]]==[POLL]*4
        if attempt and not busy:
            assert [fn for fn,_ in calls[4:]]==[POLL,POLL,READ,FINISH]
            assert calls[6][1]==PREFIX and calls[7][1][:3]==(0,0x80480000,0)
        else:
            assert len(calls)==4
        count += 1
    calls,writes = run(code,SYNC,(1,2,3,4),{},BOOT+8)
    assert [fn for fn,_ in calls]==[POLL] and not writes
    calls,writes = run(code,RAW,(1987,0x80150400,0x3400,45),{BUSY:0},BOOT+8)
    assert [fn for fn,_ in calls]==[POLL]*4+[READ,FINISH] and not writes
    assert calls[-2][1]==(1987,0x3400,0x80150400,0) and calls[-1][1][:3]==(0,0x80150400,45)
    count += 2
    for lba,size,dest,word in product((5112,5113,5114),(922*2048,923*2048,924*2048),
                                      (0x8047fffc,0x80480000,0x80480004),
                                      (0,MAGIC,*(MAGIC^(1<<bit) for bit in range(32)))):
        args = (lba,size,dest,0)
        expected = TAIL if args==FULL and word==MAGIC else args
        calls,writes = run(code,HOOK,(*args[:3],17),{BOUNDARY:word})
        assert not writes and calls==[(READ,expected)]
        count += 1
    print(count,'host cases, including all 32 single-bit boundary faults and adjacent request sizes')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    parts = assemble()
    exercise(parts)
    if len(sys.argv)>1:
        parent,current,one,two = map(Path,sys.argv[1:])
        for d,path in enumerate((one,two),1):
            with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
                data = (current/STEM.format(19,d)).read_bytes()
                assert sha256(data).hexdigest()==DISCS[d][1]
                assert data==build(src,(parent/STEM.format(18,d)).read_bytes(),d)
                s = Sectors(Target(src,data))
                for addr,blob in parts.items():
                    assert s.payload(39,addr-0x80010000,len(blob))==blob
                print('Disc',d,'reproduced, 308 executable bytes match assembly')
