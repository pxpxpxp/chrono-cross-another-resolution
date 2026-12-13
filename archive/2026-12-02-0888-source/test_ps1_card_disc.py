"""Generated-source full replay and read-only R8 verifier generation."""
from pathlib import Path
from hashlib import sha256
import io, sys, zlib
from struct import unpack_from

from ps1_controller import CACHE,DISCS,STEM,graphics,source_sector,Sectors,Target,decoded_overlay
from ps1_card import R7,restore
BLOCK=slice(2048,4096)
from ps1_tracking import Inferred,R4
from test_menu_type import replay
from test_origins import modules
from test_party_hp import GeneratedSource
import verify_r6

DIGEST={1:'95f2076f02ffb8ecf290076bc1edd008d1902239f7638e890e4571e348ca9e56',
        2:'40acf9f419de7b28088f5d3879a8ec1248e3e9910aee24ed7d8815ffd8f6d0f1'}


def verifier(out):
    text=Path(verify_r6.__file__).read_text().replace('R6','R8')
    for d in (1,2):
        assert text.count(DISCS[d][1])==1
        text=text.replace(DISCS[d][1],DIGEST[d])
    with (out/'verify_r8.py').open('x') as f:
        f.write(text)


def check(r4,r7,r8,d):
    v,p,q=[(folder/STEM.format(rev,d)).read_bytes() for rev,folder in [(4,r4),(7,r7),(8,r8)]]
    assert [sha256(data).hexdigest() for data in (v,p,q)]==[R4[d],R7[d],DIGEST[d]]
    assert modules(p)==modules(q)
    g=graphics(p)
    revised=graphics(q)
    assert restore(g)==revised
    infer=Inferred(v,modules(v)[3])
    # Sector 1057 has the same copied ranges in both inputs. Supply a
    # coherent test sector. Its overwritten bytes do not affect either patch.
    known={**infer.known,938:source_sector(bytes(2048),[]),1057:source_sector(revised[BLOCK],[])}
    class Fixture:
        def __len__(self):
            return len(infer)
    fixture=Fixture()
    fixture.known=known
    src=GeneratedSource(fixture)
    verify_r6.check_sectors(io.BytesIO(src[0:936*2352]))
    a,b=Target(src,p),Target(src,q)
    print('US disc',d,'code unchanged, including the R5 pen and R6 margins')
    changed=replay(a,b)
    mirror={1:127782,2:126946}[d]
    print("Changed",sorted(changed))
    assert changed=={36,1069,5249,*range(1229,1238),*range(mirror,mirror+9)}
    print("Checked independent stage locations",1229,mirror)
    s=Sectors(b)
    assert s.payload(1069,0,2048)==revised[BLOCK]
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
