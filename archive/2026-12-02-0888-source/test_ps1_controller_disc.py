"""Generated-source full replay and read-only R7 verifier generation."""
from pathlib import Path
from hashlib import sha256
import io, sys, zlib
from struct import unpack_from

from ps1_controller import BLOCK,CACHE,DISCS,STEM,graphics,restore,source_sector,Sectors,Target,decoded_overlay
from ps1_tracking import Inferred,R4
from test_menu_type import replay
from test_origins import modules
from test_party_hp import GeneratedSource
import verify_r6

DIGEST={1:'f118da30551f4a1486705f7d61dc6f8a6c3d9398eafdbcaa4ba1637f2d191a18',
        2:'f04ac9418d377f1bd935581ee3ef02bac2c25382a42cd55ca6c0913f4da3fa99'}


def verifier(out):
    text=Path(verify_r6.__file__).read_text().replace('R6','R7')
    for d in (1,2):
        assert text.count(DISCS[d][1])==1
        text=text.replace(DISCS[d][1],DIGEST[d])
    with (out/'verify_r7.py').open('x') as f:
        f.write(text)


def check(r4,r6,r7,d):
    v,p,q=[(folder/STEM.format(rev,d)).read_bytes() for rev,folder in [(4,r4),(6,r6),(7,r7)]]
    assert [sha256(data).hexdigest() for data in (v,p,q)]==[R4[d],DISCS[d][1],DIGEST[d]]
    assert modules(p)==modules(q)
    g=graphics(p)
    revised=graphics(q)
    assert restore(g)==revised
    infer=Inferred(v,modules(v)[3])
    # Sector 1058 has the same copied ranges in both inputs. Supply a
    # coherent test sector. Its overwritten bytes do not affect either patch.
    known={**infer.known,938:source_sector(bytes(2048),[]),1058:source_sector(revised[BLOCK],[])}
    class Fixture:
        def __len__(self):
            return len(infer)
    fixture=Fixture()
    fixture.known=known
    src=GeneratedSource(fixture)
    verify_r6.check_sectors(io.BytesIO(src[0:936*2352]))
    a,b=Target(src,p),Target(src,q)
    print('US disc',d,'code unchanged, including all R5 and R6 routines')
    changed=replay(a,b)
    mirror={1:127782,2:126946}[d]
    assert changed=={36,1070,5250,5251,*range(1229,1238),*range(mirror,mirror+9)}
    print("Checked independent stage locations",1229,mirror)
    s=Sectors(b)
    assert s.payload(1070,0,2048)==revised[BLOCK]
    assert s.payload(5113,CACHE,len(g))==revised
    for idx in (6186,6190):
        lo,hi=unpack_from('<II',s.payload(24,4*idx,8))
        start,end=lo&0x7fffff,hi&0x7fffff
        data=s.payload(start,0,(end-start)*2048)
        size=int.from_bytes(data[:4],'little')
        assert len(data)-((size+7)&~7)==(lo>>24)*8 and not any(data[size:])
        assert decoded_overlay(data,len(g),True)[0]==revised
    crc=0
    digest=sha256()
    for i in range(0,b.size,524288):
        block=b.read(i,min(524288,b.size-i))
        digest.update(block)
        crc=zlib.crc32(block,crc)
    assert verify_r6.stream_hash(src,q)==(crc,digest.hexdigest())
    print('Two BPS readers agree on CRC and SHA-256 for',b.size,'synthetic bytes.')
    print('All four message copies agree. No real BIN, runtime or hardware check.')


if __name__=='__main__':
    args=list(map(Path,sys.argv[1:]))
    for disc in (1,2):
        check(*args,disc)
    verifier(args[2])
