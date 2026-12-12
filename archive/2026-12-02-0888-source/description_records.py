"""Run .888's packet-to-line preparation on synthetic PSX ordering tables."""
from struct import pack, unpack_from
from menu_caller import Caller, MAIN
from test_alphabet import run

# Keep long input lists clear of the menu state word at 0x8007238c.
OUT, OT = 0x80050000, 0x80090000
LINES = 16+320*12
SIZE = LINES+32*52


class Records(Caller):
    word_memory = True
    max_steps = 4000000
    stops = (0x8018d59c,)

    def start(self,r,m):
        self.regions = ((MAIN,self.main),)
        r[4:8] = [OUT,0x80000000,self.ram,OT]
        r[29] = 0xc000
        m[0xc010] = self.mode
        self.mem = m
        for i in range(-4,SIZE+4,4):
            m[OUT+i] = 0xaaaaaaaa
        for i,cmd in enumerate(self.commands):
            ptr = OT+40*i
            link = (ptr+40)&0xffffff if i+1<len(self.commands) else 0xffffff
            m[ptr] = len(cmd)<<24 | link
            for j,w in enumerate(cmd,1):
                m[ptr+4*j] = w
        return 0x8018cdd4

    def observe(self,pc,r,m):
        pass

    def sprites(self,x,y,text,color=0x808080):
        for c in text:
            if c==' ':
                x += 4
                continue
            i = next(i for i in range(78) if self.main[0x3c5e+i*4]&127==ord(c))
            uv,d = unpack_from('<HH',self.main,0x3c5c+i*4)
            w,h = d>>7&15,d>>11
            adj = self.main[0x3d94+i]
            pal = 0x2c28 if self.mode==6 else 0x2c20
            yield (0x64000000|color,(y+(adj>>1))<<16 | (x-(adj&1)),pal<<16|uv,h<<16|w)
            x += w+1-(adj&1)

    def prepare(self,font,commands,ram=2<<20):
        self.ram = ram
        self.commands = [(0xe100000a if self.mode==6 else 0xe1000008,),*commands]
        ok,self.rects = run(font,'',0,0,True,call=self)
        assert self.mem[OUT-4]==self.mem[OUT+SIZE]==0xaaaaaaaa
        buf = b''.join(pack('<I',self.mem[OUT+i]) for i in range(0,SIZE,4))
        count,n,error,mode = unpack_from('<4I',buf)
        assert count<=320 and n<=32 and mode==self.mode
        rows = []
        for i in range(n):
            x,y,end,k,col,t = unpack_from('<hhhhI40s',buf,LINES+52*i)
            assert 0<=k<=39 and t[k]==0
            rows.append((x,y,end,col,t[:k].decode('ascii')))
        return ok,count,error,rows


class Transform(Records):
    """Execute the mode 0..4 path from caller through list finalization."""
    stops = (0x8018b5b0,)

    def start(self,r,m):
        super().start(r,m)
        self.regions += ((0x801d1800,self.header),)
        r[4:8] = [0]*4
        r[17],r[21] = self.mode,OT
        for i in range(0xb000,0xc000,4):
            m[i] = 0
        m.update({0x8018e00c:OUT-65536,0x8018e000:self.mode,0x8007e7a4:0,
                  0x8007238c:0,0x801f4110:1,0x801f3188:0,0x8018e110:0})
        self.draws.clear()
        self.requests = []
        return 0x8018a498

    def observe(self,pc,r,m):
        if pc==0x8018a50c:
            self.admitted = r[2]
        if pc==0x801909c8:
            self.requests.append(tuple(r[5:10]))
        if pc==0x8018b5b0:
            self.output = r[17]
        Caller.observe(self,pc,r,m)

    def linked(self):
        """Read actual rendered ink from the returned list, independent of fit calls."""
        p = self.output
        visited,ink = set(),set()
        while True:
            assert OUT-65536<=p<OUT and p not in visited
            visited.add(p)
            tag = self.mem[p]
            length = tag>>24
            assert p+4*(length+1)<=OUT
            if length:
                cmd = self.mem[p+4]>>24
                if cmd==0x60:
                    assert length==3
                    xy,wh = self.mem[p+8],self.mem[p+12]
                    x,y,w,h = xy&65535,xy>>16,wh&65535,wh>>16
                    assert x+w<=640 and y+h<=240
                    ink.update((i,j) for i in range(x,x+w) for j in range(y,y+h))
                else:
                    assert length==1 and cmd==0xe1,(hex(p),length,hex(cmd))
            if tag&0x800000:
                return ink
            p = 0x80000000|(tag&0x7fffff)
