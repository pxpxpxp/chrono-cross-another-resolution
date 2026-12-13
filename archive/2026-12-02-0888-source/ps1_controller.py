"""R7. Restore five native Controller records without moving any string or code."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import sys

from audit_hp_spacing import repack
from build_equipment_spacing import Sectors, Target, compose
from build_party_hp import source_sector, verify_mapping
from native_items import graphics
from party_spacing import PAYLOAD, SECTOR_SIZE, SOURCE_CRC, decoded_overlay, require
from ps1_margins import Headers, STEM
from verify_r6 import DISCS

# Recorded Field and Battle pages, 74.1 and 76.8 seconds. The underlying US
# bank keeps the original space, including the line break and terminator.
RESTORE={
    107:'Field Screen Controller Configuration',
    109:'Cancel/Hold down to run',
    110:'Open/Close Key Items Window',
    117:'Change direction on the spot',
    118:'Battle Screen Controller Configuration',
}
BANK=0xa0
CACHE=0x43c10
BLOCK=slice(4096,6144)


def restore(gfx):
    require(sha256(gfx).hexdigest()=='c567f47f998bdae64025ca4107ba1d8af169fa791817cbd5b19ce55261df4436',
            'Wrong R6 menu graphics')
    out=bytearray(gfx)
    for index,text in RESTORE.items():
        lo,hi=unpack_from('<HH',gfx,BANK+2*index)
        replacement=text.encode('ascii')+b'\n\0'
        require(hi-lo==len(replacement) and 4096<=BANK+lo<BANK+hi<=6144,'Record extent changed')
        out[BANK+lo:BANK+hi]=replacement
    return bytes(out)


class Direct(Headers):
    """Only permit copied fragments already known from the complete prior cached target."""
    def __init__(self,p,gfx,block=BLOCK,lba=1058):
        self.lba=lba
        super().__init__(p)
        self.data=source_sector(gfx[block],[])
        self.copied=set()

    def __getitem__(self,span):
        sector,x=divmod(span.start,SECTOR_SIZE)
        end=x+span.stop-span.start
        if end<=16:
            return super().__getitem__(span)
        require(sector==self.lba and all(i in self.copied for i in range(x,end)),
                'Read outside unchanged sector fragments')
        return self.data[x:end]


def build(p,disc):
    require(sha256(p).hexdigest()==DISCS[disc][1],'Use pinned R6')
    gfx=graphics(p)
    revised=restore(gfx)
    return install_records(p,disc,gfx,revised,BLOCK,1058,1070,378,7)


def install_records(p,disc,gfx,revised,block,src,dst,count,rev):
    """Replace one graphics sector only when the entire literal support matches."""
    require(block.stop-block.start==PAYLOAD and len(gfx)==len(revised) and
            gfx[:block.start]==revised[:block.start] and gfx[block.stop:]==revised[block.stop:],
            'Unexpected edits outside record sector')
    source=Direct(p,gfx,block,src)
    base=Target(source,p)
    expected=source_sector(revised[block],[])
    diffs={i for i in range(16,SECTOR_SIZE) if expected[i]!=source.data[i]}
    literals=set()
    for pos,n,k,ref,*_ in base.commands:
        if pos//SECTOR_SIZE!=dst or pos%SECTOR_SIZE<16:
            continue
        off=pos%SECTOR_SIZE
        if k==1:
            literals.update(range(off,off+n))
        else:
            require(k==2 and ref==src*SECTOR_SIZE+off,'Unexpected source mapping')
            source.copied.update(range(off,off+n))
    require(len(diffs)==count and diffs==literals and source.copied==set(range(16,2352))-diffs,
            'Replacement and parity support differ from original BPS literal mask')
    require(base.read(dst*SECTOR_SIZE+16,2336)==source.data[16:],'Prior direct copy mismatch')
    s=Sectors(base)
    for lba,start in ((dst,0),(5113,CACHE+block.start)):
        require(s.payload(lba,start,PAYLOAD,revised[block])==gfx[block],'Graphics copies differ')
    packed=repack(revised)
    require(decoded_overlay(packed,len(gfx),True)[0]==revised,'Unsafe compressed overlay')
    for idx in (6186,6190):
        lo,hi=unpack_from('<II',s.payload(24,4*idx,8))
        start=lo&0x7fffff
        limit=((hi&0x7fffff)-start)*PAYLOAD
        prior=s.payload(start,0,limit)
        size=int.from_bytes(prior[:4],'little')
        require(decoded_overlay(prior,len(gfx),True)[0]==gfx and not any(prior[size:])
                and limit-((size+7)&~7)==(lo>>24)*8,'Wrong staged data')
        free=(limit-len(packed))//8
        require(0<=free<=255,'Staging overflow')
        s.payload(start,0,limit,packed.ljust(limit,b'\0'))
        s.payload(24,4*idx+3,1,bytes([free]))
    edits=dict(s.edits())
    result=Target(source,compose(base,edits))
    verify_mapping(base,result,edits)
    require(result.read(dst*SECTOR_SIZE+16,2336)==expected[16:],'Wrong restored sector')
    require(graphics(result.patch)==revised and
            int.from_bytes(result.patch[-12:-8],'little')==SOURCE_CRC[disc],'Candidate mismatch')
    print(STEM.format(rev,disc),sha256(result.patch).hexdigest(),len(edits),f'changed bytes vs R{rev-1}')
    print(f'Direct LBA {dst} literal mask matches all {count} changes, including parity.',
          'Staged bytes',len(packed),'free',free*8)
    return result.patch


if __name__=='__main__':
    base,out=map(Path,sys.argv[1:])
    patches={d:build((base/STEM.format(6,d)).read_bytes(),d) for d in (1,2)}
    out.mkdir(exist_ok=False)
    for d,p in patches.items():
        (out/STEM.format(7,d)).write_bytes(p)
