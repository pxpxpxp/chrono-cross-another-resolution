"""Exercise the mode 5 primitive matcher, including the separate title pieces."""
from struct import unpack_from

from sprite_trace import Table
from test_alphabet import run


class Panel(Table):
    stops=(0x8018b278,0x8018b568,0x8018acfc)

    def instruction(self,pc):
        if pc==0x8018cdd4:
            return 0x03e00008  # stub packet preparation
        if pc==0x8018cdd8:
            return 0
        return super().instruction(pc)

    def start(self,r,m):
        super().start(r,m)
        x,y,uv,clut,w,h,page=self.record
        x+=self.x
        y+=self.y
        packet=0x80024000
        r[17],r[21]=5,packet
        length=(9 if self.quad else 4)<<24
        command=0x2c808080 if self.quad else 0x64808080
        m.update({packet:length,packet+4:command,packet+8:x|y<<16,packet+12:uv|clut<<16,
                  packet+16:(x+w)|(y<<16) if self.quad else w|h<<16,
                  packet+22:page&511,packet+26:y+h,0x8018e00c:0x20000,0x8018e000:5,
                  0x8007e7a4:0,0x8007238c:0,0x30004:0,0x30008:0,0x3000c:self.layout})
        for index,value in getattr(self,"advances",{}).items():
            m[0x80072580+index]=value
        return 0x8018a498

    def observe(self,pc,r,m):
        if pc==0x8018cdd4:
            self.context=m[0xc010]
            r[2]=self.prepared
        if pc==0x8018a7a8:
            # Sprite packets inherit a prior texture page. Quads carry their own.
            if not self.quad:
                m[0x8018e01c]=self.record[-1]&511
        if pc==0x8018a7bc:
            assert m[0x8019d1c4]==5 and m[0x8019d1c8]==0x30000
        if pc==0x801904a0 and r[16]:
            self.cursor=m.get(r[18]+20)
        super().observe(pc,r,m)
        if pc==0x8018af0c:
            self.entry=r[30]
        if pc==0x80190414:
            self.request=r[5:8]
        if pc in self.stops:
            self.stop=pc

    def panel(self,font,gfx,offset,quad=False,prepared=0):
        self.quad,self.prepared=quad,prepared
        self.record=unpack_from('<hhHHBBH',gfx,offset)
        self.entry=self.request=self.stop=None
        self.pointer=self.cursor=None
        self.draws.clear()
        self.tried.clear()
        self.budget=self.origin=None
        ok,rects=run(font,'',0,0,True,self.batched,call=self)
        self.rects=rects
        assert self.stop and (not rects or self.stop==0x8018b278)
        return {(x+i,y+j-4) for x,y,w,h in rects for i in range(w) for j in range(h)}


class Fallback(Panel):
    """Follow stock sprite and textured quad handling through the output packet link."""
    stops=(0x8018b278,0x8018b568)

    def start(self,r,m):
        pc=super().start(r,m)
        if self.quad:
            packet=0x80024000
            x,y,u,_,w,h,t=self.record
            x+=self.x
            y+=self.y
            m.update({packet+20:u+w|((t&511)<<16),packet+24:x|(y+h)<<16,
                      packet+28:u+(h<<8),packet+32:x+w|(y+h)<<16,packet+36:u+w+(h<<8)})
        self.output=None
        return pc

    def observe(self,pc,r,m):
        super().observe(pc,r,m)
        if pc==0x8018b278:
            assert r[2]==0x20028 and m[0x20000]>>24==9
            self.output=tuple(m[0x20004+4*i] for i in range(9))
