"""Standalone R20 from verified R19. Change only the title card sampler."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import unpack
import sys

from audit_hp_spacing import repack
from build_party_hp import BASE
from party_spacing import decoded_overlay, require
from ps1_asm import assemble
from ps1_margins import Sectors, Target, STEM, compose, verify_mapping, modules, PAYLOAD
from verify_r19 import DISCS, check_sectors, stream_hash

CODE = '299df01e567c5d80a5858f146a9298b3a05586eb0d19e196b9e873721ade74bc'


def update(code):
    require(sha256(code).hexdigest() == CODE,'Unexpected R19 overlay')
    body, hook = Path(__file__).with_suffix('.s').read_text().split('# dispatch')
    blocks = assemble([(0x801f5640,body),(0x801f57b0,hook)])
    require(list(map(len,blocks)) == [112,8], 'Converter budget')
    updated = bytearray(code)
    changes = []
    for pc,block in zip((0x801f5640,0x801f57b0),blocks):
        offset = pc-BASE
        updated[offset:offset+len(block)] = block
        changes.append((offset,block))
    return bytes(updated), changes


def build(source, patch, d):
    require((sha256(source).hexdigest(),sha256(patch).hexdigest()) == DISCS[d],
            'Expected paired R19 patch and clean US BIN')
    check_sectors(source)
    main,font,header,code = modules(patch)
    updated,changes = update(code)
    return install(source,patch,d,(main,font,header,code),updated,changes)


def install(source,patch,d,parts,updated,changes):
    """Write and verify both overlay copies and their two packed mirrors."""
    main,font,header,code = parts
    prior = Target(source,patch)
    sectors = Sectors(prior)
    for start in (939,5120):
        for offset,block in changes:
            old = sectors.payload(start,offset,len(block),block)
            require(old == code[offset:offset+len(block)], 'Overlay copy mismatch')
    packed = repack(updated)
    require(decoded_overlay(packed,len(code),True)[0]==updated,'Repack failed')
    for idx in (6184,6188):
        low,high = unpack('<II',sectors.payload(24,idx*4,8))
        a,b = low&0x7fffff,high&0x7fffff
        budget = (b-a)*PAYLOAD-4096
        data = sectors.payload(a,4096,budget)
        used = (int.from_bytes(data[:4],'little')+7)&~7
        require(decoded_overlay(data,len(code),True)[0]==code and not any(data[used:])
                and budget-used==(low>>24)*8,'Staged copy mismatch')
        free = (budget-len(packed))//8
        require(0<=free<=255,'Overlay exceeds allocation')
        sectors.payload(a,4096,budget,packed.ljust(budget,b'\0'))
        sectors.payload(24,idx*4+3,1,bytes([free]))
    edits = dict(sectors.edits())
    result = Target(source,compose(prior,edits))
    verify_mapping(prior,result,edits)
    require(modules(result.patch) == (main,font,header,updated),'Other menu modules changed')
    crc,digest = stream_hash(source,result.patch)
    require(crc==int.from_bytes(result.patch[-8:-4],'little'),'Wrong output CRC')
    print('US',d,len(sectors.edited),'sectors including repacks,',free*8,'bytes spare per staged copy')
    print('K'+str(d),sha256(result.patch).hexdigest(),digest)
    return result.patch


if __name__=='__main__':
    parent,one,two,out = map(Path,sys.argv[1:])
    results = {}
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            results[d] = build(src,(parent/STEM.format(19,d)).read_bytes(),d)
    out.mkdir(exist_ok=False)
    for d,data in results.items():
        (out/STEM.format(20,d)).write_bytes(data)
