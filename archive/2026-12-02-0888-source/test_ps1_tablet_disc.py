"""Verify the only changed byte in the expanded menu and replay both private R10 patches."""
from hashlib import sha256
import io
from pathlib import Path
from struct import unpack_from
import sys,zlib

from ps1_tablet import SITE, BLOCK, BODY, STEM, R9, Sector953, position
from ps1_tracking import Inferred,R4
from ps1_margins import PAYLOAD, Target, Sectors, modules, source_sector, decoded_overlay
from test_menu_type import replay
from test_party_hp import GeneratedSource
import verify_r10


def test(r4,r9,r10,d):
    v,p,q = [(folder/STEM.format(rev,d)).read_bytes() for rev,folder in ((4,r4),(9,r9),(10,r10))]
    assert [sha256(s).hexdigest() for s in (v,p,q)]==[R4[d],R9[d],verify_r10.DISCS[d][1]]
    before,after = modules(p),modules(q)
    assert before[:3]==after[:3] and after[3]==position(before[3])
    assert [i for i,(x,y) in enumerate(zip(before[3],after[3])) if x!=y]==[SITE]
    fixture = Inferred(v,modules(v)[3])
    fixture.known.update({938:source_sector(bytes(PAYLOAD),[]),953:Sector953(p,before[3]).raw})
    src = GeneratedSource(fixture)
    probe = bytearray(src[0:954*2352])
    assert verify_r10.BLOCKS[953]==BODY
    verify_r10.check_sectors(io.BytesIO(probe))
    for lba in (934,935,953):
        probe[lba*2352+24] ^= 1
        try:
            verify_r10.check_sectors(io.BytesIO(probe))
        except ValueError as e:
            assert str(lba) in str(e)
        else:
            raise AssertionError('Accepted corrupt sector')
        probe[lba*2352+24] ^= 1
    print('US disc',d,'synthetic sectors 934 935 953 and mutation checks passed')
    a,b = Target(src,p),Target(src,q)
    changed = replay(a,b)
    print('Changed LBAs',sorted(changed))
    sectors = Sectors(b)
    allowed = {36,963,5144}
    for lba in (963,5144):
        assert sectors.payload(lba,0,PAYLOAD)==after[3][BLOCK:BLOCK+PAYLOAD]
    for idx in (6184,6188):
        lo,hi = unpack_from('<II',sectors.payload(24,4*idx,8))
        start,end = lo&0x7fffff,hi&0x7fffff
        allowed.update(range(start+2,end))
        packed = sectors.payload(start,4096,(end-start)*PAYLOAD-4096)
        size = (int.from_bytes(packed[:4],'little')+7)&~7
        assert not any(packed[size:]) and len(packed)-size==(lo>>24)*8
        assert decoded_overlay(packed,len(after[3]),True)[0]==after[3]
    assert {963,5144}<=changed<=allowed
    digest = sha256()
    crc = 0
    for pos in range(0,b.size,524288):
        block = b.read(pos,min(524288,b.size-pos))
        digest.update(block)
        crc = zlib.crc32(block,crc)
    assert verify_r10.stream_hash(src,q)==(crc,digest.hexdigest())
    print('Four matching menu copies, one byte differs at 0x801defe4. Both readers agree on',
          b.size,'synthetic bytes. No clean BIN, runtime or hardware test.')


if __name__=='__main__':
    for d in (1,2):
        test(*map(Path,sys.argv[1:]),d)
