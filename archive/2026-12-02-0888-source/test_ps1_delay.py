"""Static R3000 delay checks over the two modified regions in each pinned BPS."""
from pathlib import Path
from struct import iter_unpack
from hashlib import sha256
import sys
from ps1_symbols import BASE, ENTRY, DETAIL, modules, STEM
from verify_r11 import DISCS


def reads(word):
    op,rs,rt = word>>26, (word>>21)&31, (word>>16)&31
    assert op in (0,2,4,5,9,11,12,13,14,15,33,35,37,41,43)
    if op in (2,15):
        return set()
    if op in (0,4,5,41,43):
        return {rs,rt}
    return {rs}


def check(main):
    words = {}
    for start,end in ((DETAIL,0x8018a574),(ENTRY,0x8018b200)):
        for i,(w,) in enumerate(iter_unpack('<I',main[start-BASE:end-BASE])):
            words[start+i*4] = w
    jumps = {}
    for pc,w in words.items():
        reads(w)
        op = w>>26
        if op in (4,5):
            target = pc+4+4*((w&65535)^32768)-4*32768
            assert target in words
            jumps[pc] = {target}
            if op==5 or (w>>21)&31 != (w>>16)&31:
                jumps[pc].add(pc+8)
        if op==2:
            assert (w&0x3ffffff)<<2|0x80000000==0x8018b508
            jumps[pc] = {0x8018b508}
    for pc,targets in jumps.items():
        assert pc+4 in words and pc+4 not in jumps
        assert all(t in words or t==0x8018b508 for t in targets)
    n = 0
    for pc,w in words.items():
        if w>>26 in (33,35,37):
            n += 1
            reg = (w>>16)&31
            for target in jumps.get(pc-4,{pc+4}):
                assert target in words and reg not in reads(words[target]),(hex(pc),hex(target))
    return len(words),len(jumps),n


if __name__=='__main__':
    for d in (1,2):
        p = (Path(sys.argv[1])/STEM.format(11,d)).read_bytes()
        assert sha256(p).hexdigest()==DISCS[d][1]
        words,branches,loads = check(modules(p)[0])
        print(f'US {d} checked {words} words, {branches} branch/jump slots, {loads} load delays')
