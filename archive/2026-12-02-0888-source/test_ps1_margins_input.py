"""Check R6 preflight against a separate BPS reader with deterministic test inputs."""
from hashlib import sha256
from pathlib import Path
import io
import sys
import zlib

import verify_r6
from ps1_tracking import Inferred, STEM, R4
from build_party_hp import resources
from build_equipment_spacing import Target
from test_party_hp import GeneratedSource
from test_origins import modules


def test(old,new,lighter,disc):
    p=(old/STEM.format(4,disc)).read_bytes()
    data=(new/STEM.format(6,disc)).read_bytes()
    assert sha256(p).hexdigest()==R4[disc]
    assert sha256(data).hexdigest()==verify_r6.DISCS[disc][1]
    src=resources(lighter.read_bytes())[0].source
    src.known.update(Inferred(p,modules(p)[3]).known)
    generated=GeneratedSource(src)
    sample=bytearray(generated[0:936*2352])
    verify_r6.check_sectors(io.BytesIO(sample))
    for sector in verify_r6.BLOCKS:
        for pos in (16,24,2072,2351):
            i=sector*2352+pos
            sample[i]^=1
            try:
                verify_r6.check_sectors(io.BytesIO(sample))
            except ValueError as e:
                assert str(sector) in str(e)
            else:
                raise AssertionError('Corrupt source accepted')
            sample[i]^=1
    damaged=bytearray(data)
    damaged[4096]^=1
    try:
        verify_r6.stream_hash(generated,damaged)
    except ValueError as error:
        assert 'patch CRC' in str(error)
    else:
        raise AssertionError('Corrupt patch accepted')
    target=Target(generated,data)
    digest=sha256()
    crc=0
    for at in range(0,target.size,524288):
        chunk=target.read(at,min(524288,target.size-at))
        crc=zlib.crc32(chunk,crc)
        digest.update(chunk)
    assert (crc,digest.hexdigest())==verify_r6.stream_hash(generated,data)
    assert len({ref//2352 for _,_,k,ref,*_ in target.commands if k==3})==1740
    print('US disc',disc,target.size,'generated output bytes. Two readers agree on CRC and SHA-256.')
    print('Eight sector mutations and one patch mutation rejected. Retail source still unverified.')


if __name__=='__main__':
    for disc in (1,2):
        test(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[2+disc]),disc)
