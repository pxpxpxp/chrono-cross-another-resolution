"""Build R19 standalone patches from pinned private R18 patches and clean US discs."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import pack, unpack_from
import re
import sys

import ps1_asm
from party_spacing import require
from ps1_margins import Target, Sectors, STEM, compose, verify_mapping
from verify_r18 import DISCS, check_sectors, stream_hash

SYNC, RAW, HOOK = 0x80044ee0, 0x80045e78, 0x80045fc0
LENGTHS = {SYNC:140, RAW:156, HOOK:12}
PARENT = {
    SYNC:'3d0cb7deef6fa9f25509fc39962f985ecb3d47be25e4c27de943bb5e870a8e7b',
    RAW:'f93ee6cfbfe56c2beeb0aca3a2f8d635e0395daa479fc8a4c30d3c0a42499800',
    HOOK:sha256(bytes.fromhex('213800003317010c00000000')).hexdigest(),
}
CACHE='16395cef6ed31bfbc31feed3b71db804411b1d391ea4f9921694f84b3e1aed97'


def assemble():
    src=Path(__file__).with_suffix('.s').read_text()
    parts=re.split(r'^\.org (0x[0-9a-f]+)$',src,flags=re.MULTILINE)
    labels,programs={},{}
    for address,block in zip(parts[1::2],parts[2::2]):
        base=int(address,16)
        require(base in LENGTHS and base not in programs,'Unexpected address')
        code=programs[base]=[]
        ps1_asm.parse(block,base,labels,code)
        require(4*len(code)==LENGTHS[base],'Routine size')
    require(programs.keys()==LENGTHS.keys(),'Missing routine')
    require(labels['read']==0x80044f64 and labels['resume']==0x80045ed8,'Branch targets')
    result={}
    for base,code in programs.items():
        buf=bytearray()
        for op,*args in code:
            pc=base+len(buf)
            if op=='jr' and args==['ra']:
                buf+=pack('<I',0x03e00008)
            elif op=='jal':
                dest=int(args[0],0)
                require(dest in (0x80044dd4,SYNC,0x80045ccc,0x8004600c,labels['resume']),'Unexpected call')
                buf+=pack('<I',0x0c000000|((dest>>2)&0x3ffffff))
            elif op=='bgtz' and args==['v0','wait']:
                buf+=pack('<I',0x1c400000|(((labels['wait']-pc-4)//4)&65535))
            else:
                buf+=ps1_asm.encode([[op,*args]],pc,labels)
        result[base]=bytes(buf)
    return result


def build(src,patch,d):
    require((sha256(src).hexdigest(),sha256(patch).hexdigest())==DISCS[d],
            'Expected matching clean US BIN and standalone R18 BPS')
    prior=Target(src,patch)
    s=Sectors(prior)
    require(unpack_from('<II',s.payload(24,6108*4,8))==(5113,6036),'Wrong cache extent')
    cache=s.payload(5113,0,923*2048)
    require(sha256(cache).hexdigest()==CACHE and cache[:4]==b'1KCC' and
            unpack_from('<I',cache,736*2048-4)==(0xa6a3a6c8,) and
            unpack_from('<I',cache,len(cache)-4)==(0xbcbcb4ce,),'Cache or guard mismatch')
    require(s.payload(39,0x34894,8)==pack('<II',0x4343324d,0),'Mirror guard')
    for base,new in assemble().items():
        old=s.payload(39,base-0x80010000,len(new),new)
        require(sha256(old).hexdigest()==PARENT[base],'Unknown resident function')
    edits=dict(s.edits())
    require(set(s.edited)=={144,146},'Unexpected sector change')
    out=Target(src,compose(prior,edits))
    verify_mapping(prior,out,edits)
    crc,digest=stream_hash(src,out.patch)
    require(crc==int.from_bytes(out.patch[-8:-4],'little'),'Output CRC')
    print('US',d,len(edits),'changed bytes including parity at 144 and 146')
    print('K'+str(d),sha256(out.patch).hexdigest(),digest)
    return out.patch


if __name__=='__main__':
    parent,one,two,out=map(Path,sys.argv[1:])
    results={}
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            check_sectors(f)
            results[d]=build(src,(parent/STEM.format(18,d)).read_bytes(),d)
    out.mkdir(exist_ok=False)
    for d,result in results.items():
        (out/STEM.format(19,d)).write_bytes(result)
