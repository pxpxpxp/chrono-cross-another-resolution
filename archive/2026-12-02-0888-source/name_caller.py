"""Equipment overlay and dynamic string dispatch, with mock room data."""
from struct import unpack_from
from build_party_hp import BASE
from menu_caller import Caller, TEXT
from test_alphabet import run


class Slots(Caller):
    """Observe calls made by the overlay. Stub party drawing and item lookup."""
    stops=(0x801e5a30,0x801e673c)

    def instruction(self,pc):
        if pc in (0x801d6f90,0x801d6860,0x801d57c4):
            return 0x03e00008   # return to caller
        if pc in (0x801d6f94,0x801d6864,0x801d57c8):
            return 0
        return unpack_from('<I',self.code,pc-BASE)[0]

    def start(self,r,m):
        r[29]=0xc000
        self.regions=((BASE,self.code),)
        m.update(self.stack)
        return self.begin

    def observe(self,pc,r,m):
        if pc==0x801e5a30:
            self.stack.update(m)
        if pc==0x801d6860:
            self.item=r[5]
            r[2]=TEXT+self.item*52
        if pc==0x801d57c4:
            assert r[4]==TEXT+self.item*52
            self.calls.append((self.item,r[5],r[6],r[7]))
        if pc in (0x801d6f90,0x801d6860,0x801d57c4):
            r[3:16]=[0xdeadbeef]*13

    def origins(self,code):
        self.code=code
        self.calls=[]
        self.stack={0x8007ee0c:0,0x801f4114:1,0x801f4110:1}
        for i,k in enumerate((288,292,64,68,72)):
            self.stack[0xc000+k]=i
        for self.begin in (0x801e59e8,0x801e6668):
            run(b'','',0,0,True,call=self)
        return self.calls


class Dynamic(Caller):
    """Feed a matched text record and a synthetic primitive to the .888 helper."""
    stops=(0x8018f768,0x8018f9c4,0x8018f3e4)

    def start(self,r,m):
        super().start(r,m)
        r[6],r[10],r[11]=self.y+4,0x808080,self.x
        m.update({TEXT-12:self.x,TEXT-10:self.y,TEXT-8:self.x+self.width,
                  TEXT-4:0x808080,0xa000:0x808080,0x8019d1d0:self.mode})
        stack={88:TEXT,60:0,132:0xffffff,184:TEXT-0xf1c,188:self.mode,
               192:0x20000,180:0xa000,176:0x8008,196:0x70000,
               120:0x80072580,116:0x800567d0,112:0xfefefe}
        m[TEXT-0xf1c+4]=1
        m.update({r[29]+k:v for k,v in stack.items()})
        return 0x8018efe8

    def observe(self,pc,r,m):
        super().observe(pc,r,m)
        if pc==0x801909c8:
            self.request=tuple(r[5:10])
        if pc==0x801914fc:
            self.origin=(r[16],r[20])
        if pc==0x8018f694:
            self.args=(r[2],r[3],r[4],r[5],r[7],r[8],r[11],r[18],r[30],m[0xc064])
