"""R9. Balance the three M.RES. sprites without touching code or font data."""
from pathlib import Path
from hashlib import sha256
from struct import unpack_from
import sys

from ps1_controller import CACHE, STEM, Headers, Target, Sectors, SECTOR_SIZE, PAYLOAD
from ps1_controller import graphics, source_sector, repack, decoded_overlay, require
from ps1_controller import verify_mapping, compose, SOURCE_CRC
from test_ps1_card_disc import DIGEST as R8

SITES = {0x34d8:114,0x3b0c:112,0x40f0:112}


def restore(gfx):
    require(sha256(gfx).hexdigest()=='4eab98deeb19fcfb7e28eddb363c8be09b0b24ed8d215a671fde30ea6533097a',
            'Wrong R8 graphics')
    out = bytearray(gfx)
    for addr,old in SITES.items():
        require(unpack_from('<hhHHBBH',gfx,addr)==(old,63,0x7397,0x1832,39,10,12),
                'Wrong M.RES. sprite')
        out[addr] = 113
    return bytes(out)


class Mirrors(Headers):
    """Allow only exact source-copy spans already backed by the R8 cache."""
    def __init__(self,p,gfx):
        super().__init__(p)
        self.blocks = {1056+i:source_sector(gfx[i*PAYLOAD:(i+1)*PAYLOAD],[]) for i in (6,7,8)}
        self.allowed = set()

    def __getitem__(self,span):
        sector,x = divmod(span.start,SECTOR_SIZE)
        end = x+span.stop-span.start
        if end<=16:
            return super().__getitem__(span)
        require(end<=SECTOR_SIZE and all(i in self.allowed for i in range(span.start,span.stop)),
                'Unresolved source read')
        return self.blocks[sector][x:end]


def build(p,disc):
    require(sha256(p).hexdigest()==R8[disc],'Use the pinned R8 pair')
    gfx = graphics(p)
    new = restore(gfx)
    src = Mirrors(p,gfx)
    base = Target(src,p)
    s = Sectors(base)
    expected = {}
    for i,count in ((6,37),(7,37),(8,35)):
        lba,dst = 1056+i,1068+i
        block = new[i*PAYLOAD:(i+1)*PAYLOAD]
        expected[dst] = source_sector(block,[])
        old = src.blocks[lba]
        changed = {j for j in range(16,SECTOR_SIZE) if old[j]!=expected[dst][j]}
        literals = set()
        for pos,n,k,ref,*_ in base.commands:
            sector,off = divmod(pos,SECTOR_SIZE)
            if sector!=dst or off<16:
                continue
            if k==1:
                literals.update(range(off,off+n))
            else:
                require(k==2 and ref==lba*SECTOR_SIZE+off,'Unexpected mirror mapping')
                src.allowed.update(range(ref,ref+n))
        require(len(changed)==count and literals==changed,'Literal support changed')
        require(base.read(dst*SECTOR_SIZE+16,2336)==old[16:],'Direct copy mismatch')
        for sector,off in ((dst,0),(5113,CACHE+i*PAYLOAD)):
            require(s.payload(sector,off,PAYLOAD,block)==old[24:2072],'Graphics mismatch')
    packed = repack(new)
    require(decoded_overlay(packed,len(new),True)[0]==new,'Compression mismatch')
    for idx in (6186,6190):
        lo,hi = unpack_from('<II',s.payload(24,4*idx,8))
        start = lo&0x7fffff
        limit = ((hi&0x7fffff)-start)*PAYLOAD
        prior = s.payload(start,0,limit)
        size = int.from_bytes(prior[:4],'little')
        require(decoded_overlay(prior,len(gfx),True)[0]==gfx and not any(prior[size:])
                and limit-((size+7)&~7)==(lo>>24)*8,'Wrong staged data')
        free = (limit-len(packed))//8
        require(0<=free<=255,'Stage size mismatch')
        s.payload(start,0,limit,packed.ljust(limit,b'\0'))
        s.payload(24,4*idx+3,1,bytes([free]))
    edits = dict(s.edits())
    result = Target(src,compose(base,edits))
    verify_mapping(base,result,edits)
    for dst,raw in expected.items():
        require(result.read(dst*SECTOR_SIZE+16,2336)==raw[16:],'Wrong sector parity')
    require(graphics(result.patch)==new and int.from_bytes(result.patch[-12:-8],'little')==SOURCE_CRC[disc],
            'Candidate mismatch')
    print(STEM.format(9,disc),sha256(result.patch).hexdigest(),len(edits),'changed bytes vs R8',
          len(packed),'compressed',free*8,'free',flush=True)
    return result.patch


if __name__=='__main__':
    folder,out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=False)
    for disc in (1,2):
        patch = build((folder/STEM.format(8,disc)).read_bytes(),disc)
        (out/STEM.format(9,disc)).write_bytes(patch)
