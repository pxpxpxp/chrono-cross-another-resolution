"""R16 US pair, two independent BPS reads and R3000 control/load delays."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import unpack, iter_unpack
import sys

from native_items import graphics
from party_spacing import decoded_overlay, seal
from ps1_native import (BASE, NAME, NAME_END, NAME_HASH, OVERLAY, CHECK_LOAD,
                        MAIN_COPIES, TITLE, Sectors, Target, STEM, modules, stage,
                        PAYLOAD, install, naming, load_t3)
from test_ps1_delay import reads
from test_ps1_bars import Status, Slots
import verify_r15
import verify_r16 as verifier


def controls(m,n):
    words={}
    def region(pc,data):
        for i,(w,) in enumerate(iter_unpack('<I',data)):
            words[pc+4*i]=w
    # Include the existing R15 helper and both jump sites, excluding dead space.
    for lo,hi in ((0x8018a4b4,0x8018a574),(0x8018a5a8,0x8018a5b0),
                  (0x8018aa00,0x8018b200)):
        region(lo,n[lo-BASE:hi-BASE])
    helper = 0x8018a5fc-BASE
    end = n.index(bytes.fromhex('422d060825888002'),helper)+8
    assert end<=0x8018a7a8-BASE and m[end:0x800]==n[end:0x800]
    region(BASE+helper,n[helper:end])
    region(NAME,naming())
    jumps={}
    for pc,w in words.items():
        reads(w)
        op=w>>26
        if op in (4,5):
            jumps[pc]={pc+4+4*((w&65535)^32768)-4*32768}
            if op==5 or (w>>21)&31 != (w>>16)&31:
                jumps[pc].add(pc+8)
        if op==2:
            jumps[pc]={0x80000000|((w&0x3ffffff)<<2)}
    for pc,targets in jumps.items():
        assert pc+4 in words and pc+4 not in jumps,hex(pc)
        assert all(t in words or t in (0x8018b508,0x801d759c) for t in targets)
    for pc,w in words.items():
        if w>>26 in (33,35,37):
            for t in jumps.get(pc-4,{pc+4}):
                assert (w>>16)&31 not in reads(words[t]),(hex(pc),hex(t))
    print(len(words),'words including padding,',len(jumps),'control transfers. Delay checks passed.')


def disc(root,other,source,d):
    p,q=[(folder/STEM.format(rev,d)).read_bytes() for folder,rev in ((root,15),(other,16))]
    for patch,v in ((p,verify_r15),(q,verifier)):
        assert sha256(patch).hexdigest()==v.DISCS[d][1]
    m,font,head,code=modules(p)
    n=install(m)
    updated=bytearray(code)
    updated[CHECK_LOAD:CHECK_LOAD+8]=load_t3(sum(n))
    updated[TITLE:TITLE+4]=bytes.fromhex('21100000')
    assert modules(q)==(n,font,head,updated)
    assert graphics(p)==graphics(q)
    controls(m,n)
    assert Status(n,head,1,0,0,0).origins(updated)==[
        (i,82,y,0x808080) for i,y in enumerate([196,244,292,316,340])]
    assert Slots(n,head,3,0,0,0).origins(updated)==[
        (i,82,y,0x808080) for i,y in enumerate([212,260,308,332,356])]
    with source.open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as raw:
        assert sha256(raw).hexdigest()==verifier.DISCS[d][0]
        verifier.check_sectors(f)
        a,b=Target(raw,p),Target(raw,q)
        assert a.size==b.size
        prior,s=Sectors(a),Sectors(b)
        original=bytearray(prior.payload(920,0,16*PAYLOAD))
        assert sha256(original).hexdigest()==NAME_HASH
        assert original[NAME_END-OVERLAY+128:NAME_END-OVERLAY+132]==bytes.fromhex("cc00c28f")
        original[NAME-OVERLAY:NAME_END-OVERLAY]=naming()
        assert s.payload(920,0,len(original))==original
        allowed={36,5113,928,929}
        for sector,off in MAIN_COPIES:
            assert s.payload(sector,off,len(n))==n
            allowed.update(range(sector,sector+(off+len(n)+2047)//2048))
        assert int.from_bytes(s.payload(5113,112,4),'little')==sum(n)
        for start in (939,5120):
            for off,size in [(TITLE,4)]+[(CHECK_LOAD,8)]:
                assert s.payload(start,off,size)==updated[off:off+size]
                allowed.add(start+off//PAYLOAD)
        for i in (6184,6188):
            lo,hi,end=unpack('<III',s.payload(24,i*4,12))
            x,y=lo&0x7fffff,hi&0x7fffff
            data=s.payload(x,4096,(y-x)*PAYLOAD-4096)
            assert decoded_overlay(data,len(code),True)[0]==updated
            assert stage(s,i+1,n+font)==stage(prior,i+1,m+font)
            allowed.update(range(x+2,end&0x7fffff))
        digest=sha256()
        changes=set()
        for pos in range(0,b.size,2352*256):
            take=min(b.size-pos,2352*256)
            before,after=a.read(pos,take),b.read(pos,take)
            digest.update(after)
            if before==after:continue
            for j in range(0,take,2352):
                u,v=before[j:j+2352],after[j:j+2352]
                if u!=v:
                    assert u[:24]==v[:24] and seal(v)==v
                    changes.add((pos+j)//2352)
        assert {263,1116,5267,928,929,1007,5188,5113}<=changes<=allowed,sorted(changes-allowed)
        assert verifier.stream_hash(raw,q)[1]==digest.hexdigest()==verifier.TARGET[d]
        print('US',d,len(changes),'changed sectors, parity and copies OK. Output',digest.hexdigest())
        return n,font,head,updated,graphics(q),original


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    parent,candidate,us1,us2=map(Path,sys.argv[1:])
    assert disc(parent,candidate,us1,1)==disc(parent,candidate,us2,2)
    print('Both US discs agree on menu code, name overlay, graphics and font.')
