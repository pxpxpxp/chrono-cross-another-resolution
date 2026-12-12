"""Trace the .888 numeric fitting loop through draw admission and packet emission."""
import struct
from dataclasses import dataclass, field
from hashlib import sha256

from party_spacing import BASE_PATCHES, parse, projection, raw_offset, require
from test_alphabet import TEXT, run

MAIN, OVERLAY = 0x8018a200, 0x801d1800


def read_header(path, disc):
    patch=path.read_bytes()
    require(sha256(patch).hexdigest()==BASE_PATCHES[disc], 'Unexpected source')
    read=projection(patch,parse(patch)[3])
    def payload(sector,index,count):
        return bytes(read(raw_offset(sector,index+i)) for i in range(count))
    head=payload(937,0,4096)
    for j in (6184,6188):
        start=int.from_bytes(payload(24,4*j,4),'little')&0x7fffff
        require(payload(start,0,4096)==head,'Menu dispatch headers differ')
    return head


@dataclass
class Caller:
    main: bytes
    header: bytes
    mode: int
    x: int
    y: int
    width: int
    flags: int = 5
    batched: bool = False
    begin: int = 0x801909c8
    layout: int = 0
    controller: int = 2
    draws: list = field(default_factory=list,init=False)
    tried: list = field(default_factory=list,init=False)

    def start(self,regs,memory):
        regs[4:10]=[0x8000,TEXT,self.x,self.y,0x808080,self.width<<8|self.flags]
        regs[29]=0xc000
        memory.update({0x8000:0x20000,0x8004:0x70000,0x800c:1,0x8010:1,0x8019d1c8:0,
                       0x8019d1d0:self.layout,0x8018e000:self.mode,0x801f4110:self.controller})
        if self.begin in (0x80191440,0x80193894):
            regs[9:12]=[self.width,0,8]
        return self.begin

    def instruction(self,pc):
        for base,region in ((MAIN,self.main),(OVERLAY,self.header)):
            if base<=pc<base+len(region):
                return struct.unpack_from('<I',region,pc-base)[0]
        raise AssertionError(hex(pc))

    def observe(self,pc,r,memory):
        if pc==0x80190c20:
            self.tried.append(r[23])
        if pc==0x801914fc:
            self.draws.append((r[20],r[19],r[30],r[18],r[23]))

    def draw(self,font,t):
        self.draws.clear()
        self.tried.clear()
        ok,rects=run(font,t,0,0,True,self.batched,call=self)
        assert ok==1 and rects, (t,self.tried,self.draws)
        return {(x+i,y+j-4) for x,y,w,h in rects for i in range(w) for j in range(h)}
