"""Generated-source full replay and read-only R9 verifier generation."""
from pathlib import Path
from hashlib import sha256
import io, sys, zlib
from struct import unpack_from

from ps1_controller import CACHE,DISCS,STEM,graphics,source_sector,Sectors,Target,decoded_overlay
from ps1_party import R8,restore

from ps1_tracking import Inferred,R4
from test_menu_type import replay
from test_origins import modules
from test_party_hp import GeneratedSource
import verify_r6

DIGEST={1:'ae57fd0fbbe2c0480bf73ceddb3002f77b6fc01a511603e7521a0d101a34d82f',
        2:'783e1a946344c089b6518fa9e104c711ee7d4c3d3386a461023cac046b51e17b'}


def verifier(out):
    text=Path(verify_r6.__file__).read_text().replace('R6','R9')
    for d in (1,2):
        assert text.count(DISCS[d][1])==1
        text=text.replace(DISCS[d][1],DIGEST[d])
    with (out/'verify_r9.py').open('x') as f:
        f.write(text)


def check(r4,r8,r9,d):
    v,p,q=[(folder/STEM.format(rev,d)).read_bytes() for rev,folder in [(4,r4),(8,r8),(9,r9)]]
    assert [sha256(data).hexdigest() for data in (v,p,q)]==[R4[d],R8[d],DIGEST[d]]
    assert modules(p)==modules(q)
    g=graphics(p)
    revised=graphics(q)
    assert restore(g)==revised
    infer=Inferred(v,modules(v)[3])
    # Back unchanged source spans with R8 cache bytes. Model all three
    # original X offsets at +114, including parity on the generated inputs.
    known={**infer.known,938:source_sector(bytes(2048),[])}
    for i,pos in enumerate((1240,780,240),6):
        known[1056+i]=source_sector(g[i*2048:(i+1)*2048],[(pos,114)])
    assert [j for j,(x,y) in enumerate(zip(g,revised)) if x!=y]==[0x34d8,0x3b0c,0x40f0]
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
    assert changed=={36,1074,1075,1076,5255,5256,1229,*range(1233,1238),mirror,*range(mirror+4,mirror+9)}
    print("Checked independent stage locations",1229,mirror)
    s=Sectors(b)
    assert s.payload(1074,0,6144)==revised[12288:18432]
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
    print('All four graphics copies agree. No real BIN, runtime or hardware check.')


if __name__=='__main__':
    args=list(map(Path,sys.argv[1:]))
    for disc in (1,2):
        check(*args,disc)
    verifier(args[2])
