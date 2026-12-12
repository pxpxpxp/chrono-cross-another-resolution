"""Read cached description banks from private patch bytes and step indexed calls."""
from hashlib import sha256
from struct import unpack_from
from description_overlay import Overlay, ID
from description_records import Records
from party_spacing import parse, projection, raw_offset, require
from test_alphabet import run

# Offset of the cache directory entry, pointer, byte count, triple count, digest
BANKS = {
    3:(0x90,0x806427a8,0x29a8,256,'3dd1ecb6ddc1d14d61c0acdeed0e396f3577e17c81c39099dfba9262326098b5'),
    4:(0x98,0x80645150,0x1500,65,'cc1e9f4540bcba61787d04c4c6f0cf5a36146a4a5836a7aed7a2d1caac24f9b6')
}
CHARS = {**ID,'(':1,')':2,'=':70,'%':74,"'":83}
BY_ID = {num:c for c,num in CHARS.items()}
RAM = 0x80020000


def extract(patch):
    read = projection(patch,parse(patch)[3])
    def chunk(off,n):
        # No zero filling of bytes requiring an external source.
        return bytes(read(raw_offset(5113,off+i)) for i in range(n))
    require(chunk(0,4)==b'1KCC','Unexpected cache')
    result = {}
    for mode,(pos,addr,size,count,sig) in BANKS.items():
        require(unpack_from('<II',chunk(pos,8))==(addr,size),'Unexpected directory entry')
        b = chunk(addr-0x80480000,size)
        require(sha256(b).hexdigest()==sig,'Unexpected bank')
        offsets = unpack_from(f'<{3*count+1}H',b)
        require(offsets[0]==2*len(offsets) and offsets[-1]<size and not any(b[offsets[-1]:]),
                'Bank extent')
        require(all(a<z and b.index(0,a)==z-1 for a,z in zip(offsets,offsets[1:])),
                'String boundaries')
        result[mode] = (b,offsets)
    return result


class Indexed(Overlay):
    def start(self,r,m):
        pc = super().start(r,m)
        self.regions = ((RAM,self.bank),)
        m[0x801f4410 if self.mode==3 else 0x801f4440] = RAM
        r[5 if self.mode==3 else 17] = self.slot
        for num in set(CHARS.values()) | {84,95}:
            if num in ID.values():
                continue
            # Unidentified glyphs only exercise table indexing. Their
            # containing slots are excluded from rendered comparisons.
            entry = 0x200+num*16
            ptr = 0x30000+12+2*(num-1)
            m[ptr&~3] = m.get(ptr&~3,0) | entry << ((ptr&2)*8)
            m[0x30000+entry] = 1
            m[0x30000+entry+4] = 0
            m[0x30000+entry+12] = self.metrics.get(BY_ID.get(num),8)-1
        return 0x801e7784 if self.mode==4 else pc

    def observe(self,pc,r,m):
        if pc==0x801d57c4:
            assert r[4]==RAM+self.offsets[len(self.calls)] and r[7]==0x808080
            self.calls.append((r[5],r[6]))
        elif pc==0x801d562c:
            self.glyphs.append((r[4],r[5],(r[6]-0x30200)//16))

    def slot_calls(self,p,bank,slot):
        self.bank,offsets = bank
        self.slot = slot
        self.offsets = offsets[3*slot:3*slot+4]
        self.metrics = {}
        for c,num in CHARS.items():
            if num:
                a,b = p.sprites(100,100,c+'M')
                self.metrics[c] = (b[1]&65535)-100
        run(b'','',0,0,True,call=self)
        if not slot:
            assert not self.calls and not self.glyphs
            return [],[]
        assert len(self.calls)==3
        lines = [self.bank[a:z-1] for a,z in zip(self.offsets,self.offsets[1:])]
        # The encoded loop maps 0xdb to the fourth glyph (comma).
        assert [num for x,y,num in self.glyphs]==[4 if n==219 else n-32 for t in lines for n in t if n!=32]
        return lines,self.glyphs
