"""R10 private candidate. Only change message 163 on the Elements use route."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import sys

from ps1_margins import (BASE, Headers, PAYLOAD, SECTOR_SIZE, STEM, modules, parse,
                         require, rewrite_block, source_sector)
from test_ps1_party_disc import DIGEST as R9

BLOCK = 24*PAYLOAD
BODY = '2334235e398c2c3b336fc4359502f3033c5b20d9346366b57456500bc411d1f9'
SITE = 0x801defe4-BASE


def position(code):
    require(unpack_from('<I',code,SITE)==(0x2506001a,),'Unexpected label instruction')
    return code[:SITE]+bytes([24])+code[SITE+1:]


class Sector953(Headers):
    def __init__(self,p,code):
        super().__init__(p)
        targets = [(i*SECTOR_SIZE+16,2336,2,953*SECTOR_SIZE+16) for i in (963,5144)]
        require([op[:4] for op in parse(p)[3] if op[0] in {t[0] for t in targets}]==targets,
                'Unexpected label sector copies')
        self.raw = source_sector(code[BLOCK:BLOCK+PAYLOAD],[])
        require(sha256(self.raw[16:]).hexdigest()==BODY,'Unexpected reconstructed sector')

    def __getitem__(self,span):
        sector,x = divmod(span.start,SECTOR_SIZE)
        end = x+span.stop-span.start
        if end<=16:
            return super().__getitem__(span)
        require(sector==953 and 16<=x<end<=SECTOR_SIZE,'Unresolved source')
        return self.raw[x:end]


def build(p,d):
    require(sha256(p).hexdigest()==R9[d],'Expected pinned R9 US patch')
    code = modules(p)[3]
    return rewrite_block(p,d,code,position(code),Sector953(p,code),BLOCK,10)


if __name__=='__main__':
    old,out = map(Path,sys.argv[1:])
    patches = {d:build((old/STEM.format(9,d)).read_bytes(),d) for d in (1,2)}
    out.mkdir(exist_ok=False)
    for d,data in patches.items():
        (out/STEM.format(10,d)).write_bytes(data)
