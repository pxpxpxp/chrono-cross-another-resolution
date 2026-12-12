"""Trace actual indexed text quads and the separate Items button requests."""
from hashlib import sha256
from struct import unpack_from

from build_party_hp import BASE, GRAPHICS_SIZE
from cached_text import RAM
from menu_caller import Caller
from party_spacing import parse, projection, raw_offset, require
from test_alphabet import run

FONT = 0x80030000
QUADS = 0x80050000
BUTTONS = 0x80060000


def graphics(patch):
    read = projection(patch,parse(patch)[3])
    gfx = bytes(read(raw_offset(5113,0x43c10+i)) for i in range(GRAPHICS_SIZE))
    require(sha256(gfx[0x8d3c:]).hexdigest() ==
            '09cf4bdabffedf79a9649e9cc6f212cdd6bb990285f05969cff89cc2a3917078',
            'Unexpected glyph directory')
    return gfx


def descriptor(table,num):
    offset, = unpack_from('<H',table,10+2*num)
    assert offset and unpack_from('<I',table,offset)==(1,)
    return unpack_from('<hhHHBBH',table,offset+4)


class Native(Caller):
    word_memory = True
    stops = (0x801e705c,0x801e785c)

    def start(self,r,m):
        r[29] = 0xc000
        for i in range(0xbf00,0xc020,4):
            m[i] = 0
        self.regions = ((RAM,self.bank),(FONT,self.gfx[0x8d3c:]))
        m.update({0x801f4410:RAM,0x801f4440:RAM,0x801f40d4:128,
                  0x800e6908:FONT,0x8007ee0c:0,0x1f800014:QUADS,
                  0x801f31c4:0,0x801f4000:BUTTONS})
        for i in range(QUADS,QUADS+120*40,4):
            m[i] = 0
        if self.mode==3:
            r[5] = self.slot
            return 0x801e6fe0
        assert self.mode==4
        r[18] = 0x808080
        r[17],r[22],r[23] = self.slot,318,238
        assert [self.instruction(pc) for pc in (0x801e7658,0x801e75ec)]==[0x2416013e,0x241700ee]
        return 0x801e7784

    def instruction(self,pc):
        # External primitive linker, button mapping and generic graphics engine.
        for stub in (0x800113a4,0x80022238,0x8004257c):
            if pc in (stub,stub+4):
                return 0x03e00008 if pc==stub else 0
        assert BASE<=pc<BASE+len(self.main)
        return unpack_from('<I',self.main,pc-BASE)[0]

    def observe(self,pc,r,m):
        if pc==0x801d57c4:
            assert r[4]==RAM+self.offsets[len(self.calls)]
            self.calls.append((r[5],r[6]))
        if pc==0x800113a4:
            ptr = QUADS+(len(self.commands)+getattr(self,"prefix",0))*40
            assert r[4:6]==[16,ptr] and m[ptr]==9<<24
            cmd = tuple(m[ptr+i] for i in range(4,40,4))
            assert cmd[0]==0x2c808080
            self.commands.append(cmd)
        if pc==0x80022238:
            assert r[4:6]==[0,7-len(self.icons)]
            r[2] = self.mapping[len(self.icons)]
        if pc==0x8004257c:
            assert r[6]==BUTTONS and r[7]==124+self.mapping[len(self.icons)]
            assert [m[r[29]+i] for i in (16,20,24)]==[20,0,0x808080]
            self.icons.append((r[4],r[5],r[7]))

    def trace(self,gfx,bank,slot,mapping=(7,6)):
        self.gfx,self.slot,self.mapping = gfx,slot,mapping
        self.bank,offsets = bank
        self.offsets = offsets[3*slot:3*slot+4]
        self.commands,self.icons,self.calls = [],[],[]
        run(b'','',0,0,True,call=self)
        assert len(self.calls)==(3 if slot and getattr(self,"frame",21)>=21 else 0)
        return self.commands,self.icons


class Selection(Native):
    """Run from the Items prologue with a synthetic inventory and one M name."""
    frame = 21
    row = 0

    def start(self,r,m):
        super().start(r,m)
        r[:] = [0]*32
        r[29] = 0xc108
        self.regions += ((BASE,self.main),)
        self.panels,self.names = [],[]
        m.update({0x801f414c:0,0x801f4148:self.row+1,0x801f4128:0,
                  0x801f4130:self.row,0x801f4120:self.frame,0x801f31cc:0x100a0,
                  0x801f4444:0x70000,0x80057854:0x1000,0x80058a3c:32+30,
                  0x1f800014:QUADS-20})
        for a in range(QUADS-20,QUADS,4):
            m[a] = 0
        for a in range(0x70000,0x70020,4):
            m[a] = 0
        for addr,val in ((0x70000+2*self.row,self.slot),(0x8005883c+2*self.slot,512)):
            m[addr&~3] = val << (8*(addr&2))
        return 0x801e75d8

    def observe(self,pc,r,m):
        if pc==0x8004257c and len(self.panels)<2:
            assert r[6]==BUTTONS
            self.panels.append((r[4],r[5],r[7]))
            return
        if pc==0x800113a4 and r[4]==4:
            assert r[5]==QUADS-20
            return
        if pc==0x801d57c4 and r[4]==0x80058a3c:
            assert r[5:8]==[75,46+24*self.row,0x808080]
            self.names.append(r[5:8])
            return
        if pc==0x800113a4 and r[5]==QUADS and self.names:
            assert m[QUADS+4]==0x2c808080
            self.name_quad = tuple(m[QUADS+i] for i in range(4,40,4))
            return
        if pc==0x801e7784:
            assert r[17]==self.slot and r[18]==0x808080
            # Account for the synthetic name when checking pool addresses.
            self.prefix = len(self.names)
        super().observe(pc,r,m)


def graphics_quads(gfx,request):
    """Project the axis-aligned extents for a generic graphics call, without texels."""
    x,y,num = request
    table = gfx[0x3090:]
    off, = unpack_from('<H',table,10+2*num)
    count, = unpack_from('<I',table,off)
    assert count==(14 if num==62 else 1)
    for i in range(count):
        dx,dy,u,c,w,h,t = unpack_from('<hhHHBBH',table,off+4+12*i)
        a,b = x+dx,y+dy
        assert u%256+w<=255 and (u>>8)+h<=255
        yield (0x2c808080,a|b<<16,u|c<<16,a+w|b<<16,u+w|(t&511)<<16,
               a|(b+h)<<16,u+(h<<8),a+w|(b+h)<<16,u+w+(h<<8))


def linked(p):
    """Read filled glyph pixels and half-open textured rectangles separately."""
    from description_records import OUT
    ptr = p.output
    visited,ink,boxes = set(),set(),[]
    while True:
        assert OUT-65536<=ptr<OUT and ptr not in visited
        visited.add(ptr)
        tag = p.mem[ptr]
        n = tag>>24
        assert ptr+4*(n+1)<=OUT
        if n:
            op = p.mem[ptr+4]>>24
            if op==0x60:
                assert n==3
                xy,wh = p.mem[ptr+8],p.mem[ptr+12]
                a,b,w,h = xy&65535,xy>>16,wh&65535,wh>>16
                assert a+w<=640 and b+h<=240
                ink.update((i,j) for i in range(a,a+w) for j in range(b,b+h))
            elif op==0x2c:
                assert n==9
                xy = [p.mem[ptr+i] for i in (8,16,24,32)]
                x,y = [v&65535 for v in xy],[v>>16 for v in xy]
                assert x[::2]==[min(x)]*2 and x[1::2]==[max(x)]*2
                assert y[:2]==[min(y)]*2 and y[2:]==[max(y)]*2
                boxes.append((min(x),min(y),max(x),max(y)))
            else:
                assert n==1 and op==0xe1
        if tag&0x800000:
            return ink,boxes
        ptr = 0x80000000|(tag&0x7fffff)


class Inventory(Native):
    """Step the inventory construction loop for an injected 64-bit flag word."""
    stops = ()

    def start(self,r,m):
        m.update({0x801f4444:0x70000,0x800712d8:self.flags&0xffffffff,
                  0x800712dc:self.flags>>32})
        for ptr in range(0x70000,0x70080,4):
            m[ptr] = 0xffffffff
        self.memory = m
        return 0x801e7318

    def entries(self,flags):
        self.flags = flags
        run(b'','',0,0,True,call=self)
        m = self.memory
        count = m[0x801f4148]
        slots = [m[i&~3]>>((i&2)*8)&65535 for i in range(0x70000,0x70080,2)]
        assert not any(slots[count:])
        return slots[:count]


class FullPage(Selection):
    """Step a full page with injected name data and the actual row-to-slot mapping."""
    max_steps = 800000

    def start(self,r,m):
        pc = super().start(r,m)
        assert self.slots[self.row]==self.slot and len(self.slots)==15
        m[0x801f4148] = 15
        for i,num in enumerate(self.slots):
            ptr = 0x70000+2*i
            if not (i%2):
                m[ptr] = 0
            m[ptr&~3] |= num<<((ptr&2)*8)
            addr = 0x8005883c+2*num
            m[addr&~3] = m.get(addr&~3,0) | (512<<((addr&2)*8))
        self.prefix = 0
        self.name_packets = []
        for i in range(QUADS,QUADS+440*40,4):
            m[i] = 0
        for j in range(0,len(self.label)+1,4):
            m[0x80058a3c+j] = int.from_bytes(self.label[j:j+4],'little')
        return pc

    def observe(self,pc,r,m):
        if pc==0x801d57c4 and r[4]==0x80058a3c:
            assert r[5:8]==[75,46+24*len(self.names),0x808080]
            self.names.append(r[5:8])
            return
        if pc==0x800113a4 and r[4]==16 and not self.calls:
            ptr = QUADS+40*len(self.name_packets)
            assert r[5]==ptr and m[ptr]==9<<24
            self.name_packets.append(tuple(m[ptr+i] for i in range(4,40,4)))
            return
        if pc==0x801e7784:
            assert r[17]==self.slot and r[18]==0x808080
            self.prefix = len(self.name_packets)
            return
        super().observe(pc,r,m)
