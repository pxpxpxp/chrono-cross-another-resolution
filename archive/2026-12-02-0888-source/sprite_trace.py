"""Exercise the .888 sprite lookup and the independent width-table path."""
from struct import unpack_from

from menu_caller import Caller, MAIN, OVERLAY
from test_alphabet import run


class Sprite(Caller):
    # Stop immediately after the nested draw, or before handling a miss.
    stops = (0x8018f768, 0x8018f9c4, 0x8018f50c)

    def start(self, r, m):
        super().start(r,m)
        self.regions = ((MAIN,self.main),(OVERLAY,self.header))
        # Synthetic outer list state. Y has already undergone the vertical
        # transform. The caller supplies panel X and the transformed Y.
        x,_,uv,palette,w,h,page = self.record
        r[6], r[11], r[15] = self.y, self.x+x, (self.x+x)<<16
        r[17], r[18], r[21], r[22], r[23], r[24] = 1,w,palette,uv,h,page
        m.update({0xa000:0x808080,0x801f3188:0})
        stack = {52:MAIN+0x3a0c,100:self.y,112:0xfefefe,116:0x800567d0,
                 120:0x80072580,168:0x80193c26,176:0x8008,180:0xa000,
                 188:self.layout,192:0x20000,196:0x70000}
        m.update({r[29]+k:v for k,v in stack.items()})
        return 0x8018f0bc

    def observe(self,pc,r,m):
        super().observe(pc,r,m)
        if pc == 0x801909c8:
            self.request = tuple(r[5:10])
        if pc == 0x801914fc:
            self.origin = (r[16],r[20])
        if pc in self.stops:
            self.stop = pc

    def trace(self,font,gfx,pos):
        self.record = unpack_from('<hhHHBBH',gfx,pos)
        self.draws.clear()
        self.tried.clear()
        self.request = self.origin = None
        ok,rects = run(font,'',0,0,True,self.batched,call=self)
        if self.stop != 0x8018f768 or not ok:
            assert not rects
            return set()
        assert ok == 1 and rects
        return {(x+i,y+j-4) for x,y,w,h in rects for i in range(w) for j in range(h)}


class Table(Caller):
    """Enter at 80190414 with a controlled stock advance table, supplied by the test."""
    def start(self,r,m):
        super().start(r,m)
        self.regions = ((MAIN,self.main),)
        r[5] = self.pointer
        m.update({0xc010:0x808080,0xc014:1,0xc018:1,0x8019d1c4:self.mode,
                  0x8019d1cc:0,0x8010:0x80072580,0x8019d1c8:0xa000,
                  0xa00c:5,0x801f5310:MAIN,0x801f36f0:0})
        m.update({0x80072580+i:self.width for i in range(96)})
        return 0x80190414

    def observe(self,pc,r,m):
        super().observe(pc,r,m)
        if pc == 0x80190928:
            self.tried.append((r[22],r[30]-1))
        if pc == 0x80193894:
            self.budget = r[9]
        if pc == 0x801914fc:
            self.origin = r[16],r[20]

    def trace(self,font,offset):
        self.pointer = MAIN+offset
        self.budget = self.origin = None
        self.draws.clear()
        self.tried.clear()
        ok,rects = run(font,'',0,0,True,self.batched,call=self)
        assert bool(rects) == bool(ok)
        return {(x+i,y+j-4) for x,y,w,h in rects for i in range(w) for j in range(h)}


class Frame(Table):
    """Model the two 52-byte records checked by the Customize matcher."""
    def start(self,r,m):
        super().start(r,m)
        pos = 0xaf10
        m.update({0x801f36f0:0,0x8007e7a4:self.choice,0x8007238c:1<<self.choice,
                  0xa004:2,0xa008:0,pos:0x014a00c2,pos+4:0x0013015e,
                  pos+8:0x808080,pos+52:self.left,pos+54:354,
                  pos+56:544-self.left,pos+58:16,pos+60:0x808080})
        for addr, text in ((pos+12,'Custom Window Frame'),(pos+64,self.name)):
            m.update({addr+i:v for i,v in enumerate(text.encode()+b'\0')})
        r[5] = pos+(12 if self.y==165 else 64)
        return 0x80190414

    def observe(self,pc,r,m):
        super().observe(pc,r,m)
        if pc==0x80193df0:
            self.matched = True

    def frame(self,font,i,left):
        from menu_text_metrics import HELPER_BASE, FRAME_NAMES, cstring
        self.left,self.choice,self.matched = left,i,False
        self.name = cstring(font,unpack_from('<I',font,FRAME_NAMES+4*i)[0]-HELPER_BASE)
        return self.trace(font,0)
