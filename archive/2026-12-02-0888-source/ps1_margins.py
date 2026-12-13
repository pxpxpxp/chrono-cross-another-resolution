"""R6. Place two native Items entries relative to the actual panel on US R5."""
from hashlib import sha256
from pathlib import Path
from struct import pack_into, unpack_from
import sys

from audit_hp_spacing import repack
from build_equipment_spacing import Target, Sectors, compose
from build_party_hp import BASE, source_sector, verify_mapping
from party_spacing import PAYLOAD, SECTOR_SIZE, SOURCE_CRC, decoded_overlay, require, parse
from ps1_tracking import STEM
from test_origins import modules
from verify_r5 import DISCS

BLOCK = 41*PAYLOAD
BEGIN = 0x801e7784
# Same size, same three lookups, fixed Y pitch, same button coordinates and color.
# s2 holds neutral gray from 0x801e7664. s0 walks from panel Y - 48 through Y.
WORDS = (
    0x12200015, 0x00111040,  # no selection -> 77dc, v0 = slot * 2
    0x00519821, 0x3c14801f,  # s3 = slot * 3, bank base high
    0x26d0ffd0,
    0x8e844440, 0x02602821,  # 7798 load bank, copy string index
    0x0c075a2a, 0x26730001,  # increment in lookup delay slot
    0x00402021, 0x2402009a,  # a0 = result, compare next string index to 154
    0x12620005, 0x26e50021,  # string 153 only -> panel X + 33
    0x24020006,
    0x12220002, 0x26e50004,  # slot 6 -> panel X + 4 for all three rows
    0x26e50008,              # default -> panel X + 8
    0x26060040,              # 77c8 panel Y + 16, 40, 64
    0x0c0755f1, 0x02403821,
    0x1616fff0, 0x26100018,  # loop from 77d4 to 7798
    0x2402003e, 0x1622001d,  # slot 62 only, otherwise continue at 7858
    0x00002021, 0x0c00888e, 0x24050007,
    0x02409821, 0x26e40020,  # s3 = neutral gray, first button at panel X + 32
)
SECOND = 0x801e7830


def position(code):
    require(sha256(code[BLOCK:BLOCK+PAYLOAD]).hexdigest()==
            '399a47938b754b12f6fd76ff784b3271e0feea3cbed21ce9f918d6ed24da4e5a',
            'Wrong Items block')
    require(BEGIN+4*len(WORDS)==0x801e77f8 and
            unpack_from('<I',code,SECOND-BASE)==(0x02402021,), 'Unexpected button path')
    out=bytearray(code)
    pack_into(f'<{len(WORDS)}I',out,BEGIN-BASE,*WORDS)
    pack_into('<I',out,SECOND-BASE,0x26e40020)  # same X for the second button
    return bytes(out)


class Headers:
    """Permit only dummy sync/MSF/mode bytes. All edited payloads must resolve in R5."""
    def __init__(self,p):
        self.size=parse(p)[0]
        self.header=source_sector(bytes(PAYLOAD),[])[:16]

    def __len__(self):
        return self.size

    def __getitem__(self,span):
        i=span.start%SECTOR_SIZE
        j=i+span.stop-span.start
        require(0<=i<j<=16,'Unexpected dependence on a clean sector')
        return self.header[i:j]


def build(p,d):
    require(sha256(p).hexdigest()==DISCS[d][1],'Expected US R5 BPS')
    code=modules(p)[3]
    new=position(code)
    return rewrite_block(p,d,code,new,Headers(p),BLOCK,6)


def rewrite_block(p,d,code,new,source,start,revision,*,direct=None):
    index,rem=divmod(start,PAYLOAD)
    require(not rem and len(new)==len(code) and new[:start]==code[:start] and
            new[start+PAYLOAD:]==code[start+PAYLOAD:],'Unexpected overlay extent')
    prior=Target(source,p)
    s=Sectors(prior)
    # Some cached blocks contain separate loader fields. Limit edits to the
    # proven shared span, leaving each copy's surrounding data intact.
    offset,n = direct if direct is not None else (0,PAYLOAD)
    pos = start+offset
    require(0<=offset<offset+n<=PAYLOAD and code[:pos]==new[:pos] and
            code[pos+n:]==new[pos+n:],'Unexpected direct change')
    for lba in (939+index,5120+index):
        require(s.payload(lba,offset,n,new[pos:pos+n])==code[pos:pos+n],
                'Menu code copies disagree')
    packed=repack(new)
    require(decoded_overlay(packed,len(new),True)[0]==new,'Repack failed')
    for i in (6184,6188):
        lo,hi=unpack_from('<II',s.payload(24,i*4,8))
        a,b=lo&0x7fffff,hi&0x7fffff
        limit=(b-a)*PAYLOAD-4096
        old=s.payload(a,4096,limit)
        actual=(int.from_bytes(old[:4],'little')+7)&~7
        require(decoded_overlay(old,len(code),True)[0]==code and not any(old[actual:]) and
                limit-actual==(lo>>24)*8,'Unexpected compressed overlay')
        free=(limit-len(packed))//8
        require(0<=free<=255 and ((len(packed)+7)&~7)+free*8==limit,'Repacked overlay does not fit')
        s.payload(a,4096,limit,packed.ljust(limit,b'\0'))
        s.payload(24,i*4+3,1,bytes([free]))
    edits=dict(s.edits())
    revised=Target(source,compose(prior,edits))
    verify_mapping(prior,revised,edits)
    require(int.from_bytes(revised.patch[-12:-8],'little')==SOURCE_CRC[d],'Source CRC mismatch')
    require(modules(revised.patch)[3]==new,'Staged code mismatch')
    print(*(["Intermediate"] if direct is not None else []),STEM.format(revision,d),sha256(revised.patch).hexdigest(),len(edits),f'bytes changed vs R{revision-1}')
    return revised.patch


if __name__=='__main__':
    old,out=map(Path,sys.argv[1:])
    patches={d:build((old/STEM.format(5,d)).read_bytes(),d) for d in (1,2)}
    out.mkdir(exist_ok=False)
    for disc,p in patches.items():
        (out/STEM.format(6,disc)).write_bytes(p)
