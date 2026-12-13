"""Private R5 experiment. Retain the R4 converter and correct lowercase t in four pen loops."""
from hashlib import sha256
from pathlib import Path
from struct import pack_into, unpack_from
import sys

from audit_hp_spacing import repack
from build_equipment_spacing import Target, Sectors, compose
from build_party_hp import BASE, source_sector, verify_mapping
from party_spacing import PAYLOAD, SECTOR_SIZE, SOURCE_CRC, decoded_overlay, require, parse
from test_origins import modules

R4 = {1:'dc97d6ea3f4cc9a7f4040677378c1d903588970a70ee9326f2b045b415ab8035',
      2:'b32bc8ca3c995c50760e4cae0e74e5bf08caf5894a56ebf8393e64b38b00f251'}
BLOCKS = {5:'d2ac0f75fbf9260ac5a2c7ec41736ae948c63c86841be76382d6234e6464b39b',
          6:'76cd41ca88f5f9965c75213f5f20f98bde2b705c561e4b767765e18d30a5e13a'}
START = 5*PAYLOAD
STOP = 7*PAYLOAD
STEM = 'Chrono_Cross_PS1_Layout_240p_R{}_Disc{}.bps'
# Encoded text, then ASCII measurement and ASCII drawing. Use $at only
# between these delay slots, with no call or macro instruction in between.
EDITS = {
    0x801d5470:(0,0x3861005f),  # xori at,v1,95   encoded width
    0x801d5480:(0,0x2c210001),  # sltiu at,at,1
    0x801d54a8:(0,0x00812021),  # addu a0,a0,at
    0x801d58b8:(0,0x3861005f),  # xori at,v1,95  (id 63 + 32)
    0x801d58c8:(0,0x2c210001),  # sltiu at,at,1
    0x801d58f8:(0,0x02419021),  # addu s2,s2,at  before draw and advance
    0x801d5bb4:(0,0x38a1003f),  # xori at,a1,63
    0x801d5bc0:(0,0x2c210001),
    0x801d5bc8:(0,0x00812021),  # addu a0,a0,at  in the width helper
    # The index is now 2*id+10. This is the same address as 2*(id-1)+12.
    0x801d5eac:(0x2482ffff,0x3881003f),  # xori at,a0,63
    0x801d5eb4:(0x00021040,0x00041040),  # sll v0,a0,1
    0x801d5ebc:(0x9442000c,0x9442000a),  # lhu v0,10(v0)
    0x801d5ec0:(0,0x2c210001),
    0x801d5ecc:(0,0x02419021),
}


def adjust(code):
    for i,digest in BLOCKS.items():
        require(sha256(code[i*PAYLOAD:(i+1)*PAYLOAD]).hexdigest()==digest,'Unexpected text routines')
    out=bytearray(code)
    for pc,(old,new) in EDITS.items():
        off=pc-BASE
        require(START<=off<STOP and unpack_from('<I',code,off)==(old,),'Instruction mismatch')
        pack_into('<I',out,off,new)
    return bytes(out)


class Inferred:
    """Only the data portions of LBAs 934 and 935. No clean-sector parity is exposed in R4."""
    def __init__(self,p,code):
        self.size,_,_,ops=parse(p)
        self.known={}
        for i,digest in BLOCKS.items():
            clean=929+i
            targets=((939+i)*SECTOR_SIZE+16,(5120+i)*SECTOR_SIZE+16)
            refs={(a,n,k,r) for a,n,k,r,*_ in ops if a in targets}
            require(refs=={(a,2336,2,clean*SECTOR_SIZE+16) for a in targets},
                    'Expected two direct copies of the text block')
            payload=code[i*PAYLOAD:(i+1)*PAYLOAD]
            require(sha256(payload).hexdigest()==digest,'Unexpected staged block')
            self.known[clean]=source_sector(payload,[])
    def __len__(self):
        return self.size

    def __getitem__(self,span):
        lba,x=divmod(span.start,SECTOR_SIZE)
        end=x+span.stop-span.start
        if end<=16:
            return self.known[935][x:end]
        require(lba in self.known and 16<=x<end<=SECTOR_SIZE,'Other unresolved source bytes')
        return self.known[lba][x:end]


def compose_r5(p,disc):
    require(sha256(p).hexdigest()==R4[disc],'Requires pinned R4 US disc')
    code=modules(p)[3]
    new=adjust(code)
    source=Inferred(p,code)
    prior=Target(source,p)
    s=Sectors(prior)
    for lba in (944,5125):
        require(s.payload(lba,0,STOP-START,new[START:STOP])==code[START:STOP],
                'Direct or expanded block mismatch')
    for i in (6184,6188):
        lo,hi=unpack_from('<II',s.payload(24,i*4,8))
        a,b=lo&0x7fffff,hi&0x7fffff
        limit=(b-a)*PAYLOAD-4096
        old=s.payload(a,4096,limit)
        actual=(int.from_bytes(old[:4],'little')+7)&~7
        require(decoded_overlay(old,len(code),True)[0]==code and not any(old[actual:]) and
                limit-actual==(lo>>24)*8,'Unexpected compressed overlay')
        packed=repack(new)
        free=(limit-len(packed))//8
        require(0<=free<=255 and decoded_overlay(packed,len(new),True)[0]==new,'Staging failed')
        s.payload(a,4096,limit,packed.ljust(limit,b'\0'))
        s.payload(24,i*4+3,1,bytes([free]))
    edits=dict(s.edits())
    revised=Target(source,compose(prior,edits))
    verify_mapping(prior,revised,edits)
    require(int.from_bytes(revised.patch[-12:-8],'little')==SOURCE_CRC[disc],'Source CRC mismatch')
    require(modules(revised.patch)[3]==new,'Staged code mismatch')
    for lba,sector in source.known.items():
        print('Disc',disc,'inferred LBA',lba,'SHA256 from byte 16',sha256(sector[16:]).hexdigest())
    print(STEM.format(5,disc),sha256(revised.patch).hexdigest(),len(edits),'bytes changed vs R4')
    return revised.patch


if __name__=='__main__':
    old,out=map(Path,sys.argv[1:])
    patches={d:compose_r5((old/STEM.format(4,d)).read_bytes(),d) for d in (1,2)}
    out.mkdir(exist_ok=False)
    for disc,p in patches.items():
        (out/STEM.format(5,disc)).write_bytes(p)
