"""Check all direct, cached and compressed copies on both synthetic US discs."""
from struct import unpack_from
import io
import zlib

from ps1_badge import (Path, sha256, install, MAIN_COPIES, CHECK_LOAD, stage,
                         load_t3, replace, Target, Sectors, STEM, modules, PAYLOAD, sys)
from test_ps1_tablet_disc import Inferred, R4, GeneratedSource, replay, source_sector, Sector953
from native_items import graphics
from ps1_native_ink import texture
from party_spacing import decoded_overlay
import verify_r11
import verify_r12


def verify(r4,r9,r11,r12,d):
    p4,p9,p11,p12 = [(root/STEM.format(v,d)).read_bytes()
                     for root,v in [(r4,4),(r9,9),(r11,11),(r12,12)]]
    assert sha256(p4).hexdigest()==R4[d]
    assert sha256(p11).hexdigest()==verify_r11.DISCS[d][1]
    assert sha256(p12).hexdigest()==verify_r12.DISCS[d][1]
    main,font,head,code = modules(p11)
    new = install(main)
    revised = replace(code,CHECK_LOAD,load_t3(sum(main)),load_t3(sum(new)))
    assert modules(p12)==(new,font,head,revised)
    assert graphics(p11)==graphics(p12) and texture(p11)[2]==texture(p12)[2]
    from test_ps1_delay import check
    print('US',d,'words, branch slots, load delays',check(new))
    fixture = Inferred(p4,modules(p4)[3])
    fixture.known.update({938:source_sector(bytes(PAYLOAD),[]),953:Sector953(p9,modules(p9)[3]).raw})
    src = GeneratedSource(fixture)
    probe = bytearray(src[0:954*2352])
    verify_r12.check_sectors(io.BytesIO(probe))
    for n in verify_r12.BLOCKS:
        probe[n*2352+24] ^= 1
        try:
            verify_r12.check_sectors(io.BytesIO(probe))
        except ValueError as err:
            assert str(n) in str(err)
        else:
            raise AssertionError('Wrong sector accepted')
        probe[n*2352+24] ^= 1
    a,b = Target(src,p11),Target(src,p12)
    old,s = Sectors(a),Sectors(b)
    allowed = {36,5113,1007,5188}
    for sector,off in MAIN_COPIES:
        assert s.payload(sector,off,len(main))==new
        assert old.payload(sector,off,len(main))==main
        allowed.update(range(sector,sector+(off+len(main)+2047)//2048))
    assert int.from_bytes(s.payload(5113,112,4),'little')==sum(new)
    for sector in (1007,5188):
        assert s.payload(sector,0,PAYLOAD)==replace(old.payload(sector,0,PAYLOAD),
                  CHECK_LOAD%PAYLOAD,load_t3(sum(main)),load_t3(sum(new)))
    for idx in (6184,6188):
        lo,hi,last = unpack_from('<III',s.payload(24,idx*4,12))
        start,end = lo&0x7fffff,hi&0x7fffff
        allowed.update(range(start+2,last&0x7fffff))
        packed = s.payload(start,4096,(end-start)*PAYLOAD-4096)
        size = (int.from_bytes(packed[:4],'little')+7)&~7
        assert not any(packed[size:]) and len(packed)-size==(lo>>24)*8
        assert decoded_overlay(packed,len(code),True)[0]==revised
        assert stage(s,idx+1,new+font)==stage(old,idx+1,main+font)
    print('US',d,'module copies, loader sums, overlays, font, graphics and inferred-sector guards passed')
    changed = replay(a,b)
    assert {263,1116,5267,1007,5188,5113}<=changed<=allowed,changed-allowed
    digest,crc = sha256(),0
    for pos in range(0,b.size,524288):
        block = b.read(pos,min(524288,b.size-pos))
        digest.update(block)
        crc = zlib.crc32(block,crc)
    assert verify_r12.stream_hash(src,p12)==(crc,digest.hexdigest())
    print('Two readers agree on',b.size,'synthetic bytes. No clean image or runtime checked.')


if __name__=='__main__':
    for disc in (1,2):
        verify(*map(Path,sys.argv[1:]),disc)
