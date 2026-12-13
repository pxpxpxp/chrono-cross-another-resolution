"""Private PS1 Layout acceptance tests. No emulator, media or firmware required."""
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack

from build_equipment_spacing import Sectors, Target
from build_menu_type import MAIN_COPIES, MAIN_SIZE, FONT_SIZE, FONT_COPIES, CHECK_LOAD, fnv, load_t3, stage
from build_party_hp import resources
from build_ps1_layout import name, install
from menu_caller import Caller
from party_spacing import BASE_PATCHES, PAYLOAD, decoded_overlay
from test_alphabet import run
from test_menu_type import replay
from test_party_hp import GeneratedSource

BANK = 0x80040000
OT = 0x80090000


class Frame(Caller):
    word_memory = True
    max_steps = 3000000
    stops = (0x8018b5b0,)

    def start(self,r,m):
        # After acquire_scratch. No function calls between here and the epilogue.
        r[17], r[21], r[29] = self.mode, OT, 0x8001f000
        m.update({0x8018e00c:BANK,0x8018e000:self.mode,0x8018e110:0,0x8018e11c:0})
        ptr = OT
        for i, cmd in enumerate(self.commands):
            assert len(cmd) <= 255
            after = ptr + 4*(len(cmd)+1)
            link = after & 0xffffff if i < len(self.commands)-1 else self.end
            m[ptr] = len(cmd)<<24 | link
            for j, word in enumerate(cmd,1):
                m[ptr+4*j] = word
            ptr = after
        self.mem = m
        self.inputs = {p:v for p,v in m.items() if OT <= p < ptr}
        self.before = dict(m)
        return 0x8018a498

    def observe(self,pc,r,m):
        if pc == 0x8018b5b0:
            self.result = r[17]

    def draw(self,commands,valid=True,end=0xffffff):
        self.commands,self.end = commands,end
        run(b'', '', 0,0,True,call=self)
        assert all(self.mem[p] == v for p,v in self.inputs.items())
        for p,v in self.mem.items():
            if not BANK <= p < BANK+65536 and p not in (0x8018e10c,0x8018e118,0x8018e11c,0x8018e110):
                assert self.before[p] == v
        assert self.result == (BANK if valid else 0), (commands[:2],self.result)
        if not valid:
            assert self.mem[0x8018e110]==1
            return []
        assert self.mem[0x8018e11c]==1
        pos,out = self.result,[]
        while True:
            tag = self.mem[pos]
            if tag == 0xffffff:
                break
            n = tag>>24
            end = pos+4+4*n
            assert n and end<BANK+65536 and (tag & 0xffffff)==(end & 0xffffff)
            out.append(tuple(self.mem[p] for p in range(pos+4,end,4)))
            pos = end
        return out


def xy(x,y):
    return (x&65535) | (y&65535)<<16


def unpack_pairs(commands):
    """Check the underlay and bright phase, then return one logical command per input."""
    rows = iter(commands)
    logical = []
    for base in rows:
        if base[0] in (0x2c404040,0x2c4e4e4e):
            top = next(rows)
            assert len(base)==len(top)==9 and top[0]==0x2c808080
            assert top[1:5:2]==base[1:5:2]
            assert all(top[i]==base[i]+256 for i in (2,4))
            if top[6]+256==base[6]:
                # R4 odd cells carry the extra row in the dim pass.
                assert base[0]==0x2c404040 and (top[4]>>16&0x19f) in (8,10)
                assert all(base[i]==(top[i]+65536)&0xffffffff for i in (5,7))
                assert top[8]+256==base[8]
                for q in (base,top):
                    assert (q[6]&65535)-(q[2]&65535)==512*((q[5]-q[1])>>16&65535)
                logical.append((top[0],*base[1:6],top[6],base[7],top[8]))
            else:
                assert top[1::2]==base[1::2]
                assert all((a>>8&255)<255 and b==a+256 for a,b in zip(base[2::2],top[2::2]))
                logical.append((top[0],*base[1:]))
        else:
            logical.append(base)
    return logical


def test_renderer(main, gfx):
    from native_items import descriptor
    f = Frame(main,b'',0,0,0,0)
    a = (0xe100006d,0xe3000000 | (17<<10) | 25,0xe4000000 | (447<<10) | 639,
         0xe5000000 | ((-5&2047)<<11) | 31,0xe6000001)
    b = (a[0],0xe3000000 | (8<<10) | 25,0xe4000000 | (223<<10) | 639,
         0xe5000000 | ((-3&2047)<<11) | 31,a[4])
    for mode in range(9):
        f.mode = mode
        assert f.draw([(),a,()]) == [(w,) for w in b]
    total = 0
    for op in range(32,64):
        for pos in (-31,0,1,121,231,447):
            before,after = [op<<24|0x123456],[op<<24|0x123456]
            for i in range(4 if op&8 else 3):
                if i and op&16:
                    before.append(0xabcdef)
                    after.append(0xabcdef)
                y = pos+i*7
                before.append(xy(317-i,y))
                after.append(xy(317-i,y//2))
                if op&4:
                    before.append((0x34f6 if i==0 else 0x6d)<<16 | (3+i))
                    after.append(before[-1])
            assert f.draw([before]) == [tuple(after)]
            total += 1
    for op in range(64,96):
        before,after = [op<<24],[op<<24]
        for i in range(5 if op&8 else 2):
            if i and op&16:
                before.append(0xabcdef)
                after.append(0xabcdef)
            before.append(xy(14-i,11*i))
            after.append(xy(14-i,11*i//2))
        if op&8:
            before.append(0x50005000)
            after.append(0x50005000)
        assert f.draw([before]) == [tuple(after)]
        total += 1
    for op in range(96,128):
        for x,y in ((-1,-5),(340,240),(0,0),(140,117)):
            width,height = ((11,13),(1,1),(8,8),(16,16))[op>>3&3]
            cmd = [op<<24|0x808080, xy(x,y)]
            if op&4:
                cmd.append(0x34f60103)
            if op&24 == 0:
                cmd.append(xy(width,height))
            out = unpack_pairs(f.draw([[a[0]]+cmd]))[-1]
            y0,y1 = y//2,max(y//2+1,(y+height)//2)
            if op&4:
                expected = ((0x2c|op&3)<<24|0x808080,xy(x,y0),0x34f60103,xy(x+width,y0),
                            0x006d0103+width,xy(x,y1),0x103+height*256,
                            xy(x+width,y1),0x103+height*256+width)
            else:
                expected = ((0x60|op&3)<<24|0x808080,xy(x,y0),xy(width,y1-y0))
            assert out == expected, (op,x,y,out,expected)
            total += 1
    print(total,'polygon, line and rectangle cases plus 9 mode inputs with packed state commands')
    # Run the original Equipment list IDs and digit descriptors through the installed code.
    from test_recovery import packet
    from struct import unpack_from
    table = gfx[0x3090:]
    count = 0
    for n in (7,47,48,52,110,*range(21,31)):
        offset, = unpack_from('<H',table,10+2*n)
        size, = unpack_from('<I',table,offset)
        for i in range(size):
            d = unpack_from('<hhHHBBH',table,offset+4+12*i)
            x,y,u,c,w,h,page = d
            for quad in (False,True):
                cmds = packet(d,42,42,quad)
                result = unpack_pairs(f.draw(cmds))[-1]
                color = 0x2c484848 if (u,c,w,h)==(0x1158,0x34f6,96,2) else 0x2c808080
                assert result[:4]==(color,xy(x+42,(y+42)//2),c<<16|u,xy(x+42+w,(y+42)//2))
                assert result[5] == xy(x+42,(y+42+h)//2)
                assert result[7] == xy(x+42+w,(y+42+h)//2)
                assert result[4]>>16 == page&511
                count += 1
    print(count,'descriptor projections on both packet forms')
    # Mixed streams used to inherit a stale length register on line commands.
    for op in range(64,96):
        line = [op<<24,xy(12,13)]
        if op&16:
            line.append(0x808080)
        line.append(xy(218,13))
        if op&8:
            line.append(0x50005000)
        for prefix in [(0xe1000008,), (0x600000ff,xy(7,7),xy(8,4)),
                       (0x64808080,xy(22,34),0x2c201220,xy(9,14))]:
            state = (0xe1000008,)
            expected = f.draw([state,prefix])+f.draw([line])
            assert f.draw([state,prefix,line]) == f.draw([state+prefix+tuple(line)]) == expected
    print('192 packed and separate mixed-line regressions passed')
    for y in range(448):
        for op in (0x28,0x2a,0x2c,0x2e):
            rule = [op<<24|0x808080]
            for i in range(4):
                rule.append(xy(40+(i&1)*176,y+(i>>1)))
                if op&4:
                    rule.append(0x100+i)
            result, = f.draw([rule])
            points = result[1::2] if op&4 else result[1:]
            assert [w>>16 for w in points]==[y//2]*2+[y//2+1]*2
    print('1792 one-pixel rule cases retained positive height')
    text = (0x64808080,xy(100,81),0x2c201220,xy(9,13))
    framed = [(0xe1000008,)]
    for n in (1,330,819,820,1638):
        result = f.draw(framed+[text]*n)
        assert len(result)==1+(2*n if n<=819 else n)
        assert len(unpack_pairs(result))==n+1
    f.draw(framed+[text]*1639,False)
    print('Second sample enabled through 819 test glyphs, single-pass retry at 820 and 1638')
    assert len(f.draw([text]*1638))==1638
    f.draw([text]*1639,False)
    f.draw([()],False,end=OT&0xffffff)
    f.draw([()],False,end=1)
    f.draw([()],False,end=0x200000)
    for bad in ((0x64808080,), (0x28000000,0,0,0), (0x48000000,0,1), (0xa0000000,)):
        f.draw([bad],False)
    print('Capacity, cyclic and invalid pointers, truncated commands and transfer rejection passed')


def verify(path, patch, disc, native):
    original = path.read_bytes()
    assert sha256(original).hexdigest()==BASE_PATCHES[disc]
    base,code,gfx = resources(original)
    src = GeneratedSource(base.source)
    a,b = Target(src,original),Target(src,patch)
    print('Disc',disc,sha256(patch).hexdigest())
    delta = replay(a,b)
    a,b = Sectors(a),Sectors(b)
    main,helper = a.payload(263,0,MAIN_SIZE),a.payload(279,0,FONT_SIZE)
    new = main if native else install(main)
    revised = bytearray(code)
    revised[9*2048+476],revised[9*2048+596] = 84,96
    revised[CHECK_LOAD:CHECK_LOAD+8] = load_t3(sum(new))
    sprites = bytearray(gfx)
    sprites[0x34d8] = 114
    allowed = {36,948,5129,1007,5188,1074,5113,5113+(0x43c10+0x34d8)//PAYLOAD}
    if native:
        from test_interlace import verify_native
        verify_native(a,b,code,revised,allowed)
    else:
        from build_party_hp import BASE
        for pc,old,y in ((0x801e7028,356,364),(0x801e704c,372,388)):
            pos = pc-BASE
            assert revised[pos:pos+4]==pack('<I',0x24060000|old)
            revised[pos:pos+4] = pack('<I',0x24060000|y)
        for lba in (980,5161):
            assert b.payload(lba,0,PAYLOAD)==revised[41*PAYLOAD:42*PAYLOAD]
            allowed.add(lba)
    for sector,offset in MAIN_COPIES:
        assert b.payload(sector,offset,len(new))==new
        allowed.update(range(sector,sector+(offset+len(new)+2047)//2048))
    for sector,offset in FONT_COPIES:
        assert b.payload(sector,offset,len(helper))==helper
    assert b.payload(5113,112,8)==pack('<II',sum(new),fnv(helper))
    for sector in (948,5129):
        assert b.payload(sector,0,PAYLOAD)==base.source.known[938][24:2072]
    for sector,pos in ((1068,0),(5113,0x43c10)):
        assert b.payload(sector,pos+6*PAYLOAD,PAYLOAD)==base.source.known[1062][24:2072]
    for sector in (1007,5188):
        assert b.payload(sector,1636,8)==load_t3(sum(new))
    for i in (6184,6185,6186,6188,6189,6190):
        lo,hi = unpack('<II',b.payload(24,i*4,8))
        lo,hi = lo&0x7fffff,hi&0x7fffff
        assert lo == (int.from_bytes(a.payload(24,4*i,4),'little')&0x7fffff)
        allowed.update(range(lo,hi))
        if i in (6185,6189):
            assert stage(a,i,main+helper)==stage(b,i,new+helper)
        else:
            skip = 4096 if i in (6184,6188) else 0
            data = b.payload(lo,skip,(hi-lo)*2048-skip)
            expected = revised if skip else sprites
            assert decoded_overlay(data,len(expected),True)[0]==expected
    assert delta <= allowed
    print('All direct, cache and staged readbacks passed. Recovered PS1 coordinate sectors agree.')
    return new,sprites


if __name__ == '__main__':
    import sys
    one,two,out = map(Path,sys.argv[1:])
    for native in (True,False):
        print(name(native))
        results = [verify(path,(out/f'{name(native)}{disc}.bps').read_bytes(),disc,native)
                   for disc,path in enumerate((one,two),1)]
        assert results[0]==results[1]
        if not native:
            test_renderer(*results[0])
    print('Host checks only. No live emulator or hardware test.')
