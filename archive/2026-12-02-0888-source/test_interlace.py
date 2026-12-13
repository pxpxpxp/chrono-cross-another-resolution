"""Host-check 480i initialization and both submission routes."""
from struct import unpack_from
from build_party_hp import BASE
from menu_caller import Caller
from ps1_interlace import CALLS, SECTORS, DISP, DRAW, SUBMIT
from test_alphabet import run


class NativeCalls(Caller):
    word_memory = True
    stops = (0x801d3ec8, 0x801d94fc, 0x801d3f3c)

    def start(self, r, m):
        r[4],r[16],r[18],r[29],r[31] = 0x8007f6f4,0x8007ee88,0x801f4100,0xc000,0x801d3ec8
        if self.begin == 0x80480860:
            m.update({0x801f5310:0, 0x8007eaa8:self.pad, 0x8068000c:16, 0x80680010:0})
        self.events = []
        return self.begin

    def instruction(self, pc):
        # Observe the arguments of the external graphics routines.
        for addr in (0x80011164,0x80011224,SUBMIT,0x80011fb0,0x80011c34,0x8003ccb0):
            if pc in (addr,addr+4):
                return 0x03e00008 if pc==addr else 0
        for base,data in ((BASE,self.main),(0x80480000,self.header)):
            if base <= pc < base+len(data):
                return unpack_from('<I',data,pc-base)[0]
        raise AssertionError(hex(pc))

    def observe(self, pc, r, m):
        if pc in self.stops:
            self.state = (pc,r[4],r[29],r[31])
        elif pc in (0x80011fb0,0x80011c34,0x8003ccb0):
            self.events.append((pc,r[4]))
        elif pc==SUBMIT:
            self.events.append((pc,r[4]))
        elif pc in (0x80011164,0x80011224):
            self.events.append((pc,r[7],m[r[29]+16]))

    def check(self):
        self.begin = 0x801d9478
        run(b'','',0,0,True,call=self)
        assert self.events == [(0x80011164,512,448),(0x80011224,512,448)]*2
        for start,self.pad in [(0x801f4c10,0)]+[(0x80480860,pad) for pad in (0,1,0x400,0x700,0xff0400)]:
            self.begin = start
            run(b'','',0,0,True,call=self)
            assert self.events == [(SUBMIT,0x8007f6f4)]
            assert self.state == (0x801d3ec8,0x8007f6f4,0xc000,0x801d3ec8),self.state
        self.begin = 0x801d3f24
        run(b'','',0,0,True,call=self)
        assert self.events == [(0x80011fb0,0),(0x80011c34,1),(0x8003ccb0,1)]
        assert self.state[2:]==(0xc000,0x801d3f3c)
        print('Exit calls GPU drain, blank and native cleanup in order.')
        print('512 x 448 setup for both buffers. Direct and five cached inputs retain the OT argument and restore SP and RA.')


def verify_native(a,b,code,revised,allowed):
    # Compare both copies against their own baselines. The cache has separate timing code.
    for sector in SECTORS:
        for first in (939,5120):
            allowed.add(first+sector)
            expected = bytearray(a.payload(first+sector,0,2048))
            for pc,(_,target) in CALLS.items():
                if (pc-BASE)//2048 == sector:
                    i = (pc-BASE)%2048
                    expected[i:i+4] = (0x0c000000 | (target&0xfffffff)//4).to_bytes(4,'little')
            if sector == 2:
                expected[0x734:0x738] = bytes.fromhex("2cf3000c")
            if sector == 13:
                expected[0x4a0:0x4a4] = bytes.fromhex('c0011124')
            if sector == 68:
                expected[0x410:0x418] = bytes.fromhex('6949000800000000')
            assert b.payload(first+sector,0,2048)==expected
            if first == 939:
                revised[sector*2048:(sector+1)*2048] = expected
    assert b.payload(5122,0x6c0,4)==bytes.fromhex('1802120c')
    assert b.payload(941,0x6c0,4)==bytes.fromhex('04d3070c')
    assert a.payload(5113,0,4096)==b.payload(5113,0,4096)
    assert [sum(v[1]==target for v in CALLS.values()) for target in (DISP,DRAW,SUBMIT)]==[4,4,4]
    NativeCalls(revised,b.payload(5113,0,4096),0,0,0,0).check()
