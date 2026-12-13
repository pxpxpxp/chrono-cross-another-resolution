"""Probe the miniature grid sampler, five names, stored copies and original disc mapping."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import unpack
import sys

from name_caller import Slots
from test_alphabet import run
from native_items import graphics
from party_spacing import decoded_overlay, seal
from ps1_bars import (install, revise, CALLERS, OVERLAY, CHECK_LOAD, MAIN_COPIES,
                      Sectors, Target, STEM, modules, stage, PAYLOAD)
from test_ps1_delay import check
from test_ps1_layout import Frame, xy, test_renderer
from test_ps1_samples import exercise
from test_ps1_symbols import indexed, mixed
import verify_r12
import verify_r13


class Status(Slots):
    """Execute Status draws with stubbed lookup and emission. Use a populated party."""
    stops = (0x801dcf6c,)

    def origins(self, code):
        self.code, self.calls = code, []
        self.stack = {0xc020:42,0xc02c:180,0xc030:228,0xc034:276,
                      0xb014:0,0x800719ac:0}
        for i in range(5):
            self.stack[0x8006ebc8+32+2*i]=i
        self.begin=0x801dce50
        run(b'','',0,0,True,call=self)
        return self.calls

    def start(self,r,m):
        r[21]=0xb000
        return super().start(r,m)


def bars(m,n):
    counter = hits = 0
    for mode in range(9):
        old,new = [Frame(main,b'',mode,0,0,0) for main in (m,n)]
        for page in [13,109,12]:
            for state in [(),(0xe6000002,),(0xe2000001,),(0xe6000002,0xe6000000)]:
                for y in [43,58,60,62,226,310]:
                    base = (0x64808080,xy(173,y),0x36f6b0f0,xy(5,3))
                    for i,delta in ((0,0),(0,1),(0,0x01000000),(0,0x2000000),(2,1),
                                    (2,256),(2,65536),(3,1),(3,0x10000)):
                        q = list(base)
                        q[i] ^= delta
                        seq = [(0xe1000000|page,)+state,tuple(q)]
                        expected = old.draw(seq)
                        if page!=12 and len(state)!=1 and not delta and not y%2:
                            expected[-1]=tuple(a+256 if z in (2,4) else a
                                               for z,a in enumerate(expected[-1]))
                            hits+=1
                        assert new.draw(seq)==expected,(mode,page,state,y,i,delta)
                        counter+=1
    print(counter,'bar and exclusion streams,',hits,'eligible')


def disc(root,other,source,d, *, original_origins=False):
    if original_origins:
        import verify_r14 as verifier
        version,shift_new = 14,0
    else:
        verifier = verify_r13
        version,shift_new = 13,-4
    p,q=[(folder/STEM.format(rev,d)).read_bytes() for folder,rev in ((root,12),(other,version))]
    for patch,v in ((p,verify_r12),(q,verifier)):
        assert sha256(patch).hexdigest()==v.DISCS[d][1]
    m,font,head,code=modules(p)
    n=install(m)
    updated=revise(code,m,n,original_origins=original_origins)
    assert modules(q)==(n,font,head,updated)
    assert graphics(p)==graphics(q)
    print('US',d,'words, branches and loads',check(n))
    for block,overlay,shift in ((m,code,0),(n,updated,shift_new)):
        assert Status(block,head,1,0,0,0).origins(overlay)==[
            (i,82,y+shift,0x808080) for i,y in enumerate([196,244,292,316,340])]
    assert Slots(n,head,3,0,0,0).origins(updated)==[
        (i,82,y+shift_new,0x808080) for i,y in enumerate([212,260,308,332,356])]
    with source.open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as raw:
        assert sha256(raw).hexdigest()==verifier.DISCS[d][0]
        verifier.check_sectors(f)
        a,b=Target(raw,p),Target(raw,q)
        prior,s=Sectors(a),Sectors(b)
        allowed={36,5113}
        for sector,off in MAIN_COPIES:
            assert s.payload(sector,off,len(n))==n
            allowed.update(range(sector,sector+(off+len(n)+2047)//2048))
        assert int.from_bytes(s.payload(5113,112,4),'little')==sum(n)
        for start in (939,5120):
            for off,size in [(pc-OVERLAY,4) for pc in CALLERS]+[(CHECK_LOAD,8)]:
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
        required = {263,1116,5267,1007,5188,5113}
        if original_origins:
            assert changes.isdisjoint({959,5140,978,5159})
        else:
            required.update({959,5140,978,5159})
        assert required<=changes<=allowed
        assert verifier.stream_hash(raw,q)[1]==digest.hexdigest()
        print(len(changes),'changed and sealed sectors, two readers agree',digest.hexdigest())
    return p,m,n,updated,graphics(p)


if __name__=='__main__':
    parent,candidate,us1,us2=map(Path,sys.argv[1:])
    p,m,n,code,gfx=disc(parent,candidate,us1,1)
    assert disc(parent,candidate,us2,2)[1:]==(m,n,code,gfx)
    bars(m,n)
    test_renderer(n,gfx)
    exercise(n,gfx,positional_lift=False)
    indexed(p,m,n,code,gfx,'R12/R13')
    mixed(m,n)
