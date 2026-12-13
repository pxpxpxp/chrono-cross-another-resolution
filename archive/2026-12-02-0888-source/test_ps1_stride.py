"""Independent native-cell oracle for the installed PS1 Layout renderer."""
from pathlib import Path
import sys
from collections import Counter
from hashlib import sha256

from build_ps1_layout import name
from cached_text import CHARS, extract
from native_items import Native, descriptor, graphics
from test_origins import modules
from test_ps1_layout import Frame, xy
from test_recovery import packet


def expected(c):
    """Draw the adjacent rows of an unscaled native cell, using exact 2:1 steps."""
    x,y = c[1]&65535, (c[1]>>16&65535)^32768
    y = (y-32768)//2
    w,h = (c[3]-c[1])&65535, (c[5]-c[1])>>16&65535
    uv = c[2]&65535
    assert (c[4]&65535)==uv+w and c[6]==uv+256*h and c[8]==c[6]+w
    assert 3<=h<=20 and uv//256+h<255
    a = c[0]&255
    assert c[0]==0x2c000000+a*0x10101 and 0<a<=128
    result = []
    for start,level in ((h%2,(a*78+64)//128),(1-h%2,a)):
        indices = list(range(start,h,2))
        bottom = y+len(indices)
        u = uv+256*start
        v = u+512*len(indices)
        result.append((0x2c000000+level*0x10101,xy(x,y),c[2]&0xffff0000|u,xy(x+w,y),
                       c[4]&0xffff0000|(u+w),xy(x,bottom),v,xy(x+w,bottom),v+w))
    return result


def rows(c, pair):
    """Sample row indices implied by constant vertical slope, with two rounding models."""
    origin = c[2]>>8&255
    h = c[6]//256-origin
    for bias in (0,1):
        samples = []
        for cmd in pair:
            n = (cmd[5]-cmd[1])>>16&65535
            v = (cmd[2]>>8&255)-origin
            span = (cmd[6]-(cmd[2]&65535))//256
            samples.extend(v+(2*i*span+bias*n)//(2*n) for i in range(n))
        assert sorted(samples)==list(range(h)), (c,pair)


class LineTrace(Native):
    def observe(self,pc,r,m):
        super().observe(pc,r,m)
        if pc==0x800113a4:
            self.lines.append(len(self.calls)-1)


def compare(prior, data, bank, gfx):
    # Track actual indexed calls to separate neighbouring lines from punctuation.
    before = modules(prior)
    assert extract(prior)==bank and graphics(prior)==gfx
    for mode in (3,4):
        for rev,bundle in [('R2',before),('R3',data)]:
            q = LineTrace(bundle[3],b'',mode,0,0,0)
            frame = Frame(bundle[0],b'',mode,0,0,0)
            hits,slots,gaps,extra = 0,0,[],0
            for slot in range(1,(len(bank[mode][1])-1)//3):
                q.lines = []
                cmds,_ = q.trace(gfx,bank[mode],slot)
                if not cmds:
                    continue
                out = frame.draw(cmds)
                extra += len(out)-len(cmds)
                boxes = []
                j = 0
                for k,line in enumerate(q.lines):
                    if out[j][0]==0x2c4e4e4e:
                        j += 1
                    c = out[j]
                    j += 1
                    assert (cmds[k][1]&65535)==(c[1]&65535)
                    boxes.append((line,c[1]&65535,c[1]>>16,c[3]&65535,c[5]>>16))
                assert j==len(out) and len(boxes)==len(cmds)
                amount = sum(1 for a,x,y,r,b in boxes for d,u,v,w,z in boxes
                             if a<d and x<w and u<r and y<z and v<b)
                hits += amount
                slots += bool(amount)
                for line in (0,1):
                    ends = [r[4] for r in boxes if r[0]==line]
                    starts = [r[2] for r in boxes if r[0]==line+1]
                    if ends and starts:
                        gaps.append(min(starts)-max(ends))
            assert (hits,slots)==((278,82) if mode==3 and rev=='R2' else (0,0))
            if rev=='R3':
                assert min(gaps)>=2
            print('Equipment' if mode==3 else 'Items',rev,extra,'dual draws,',hits,
                  'cross-line box intersections in',slots,'slots, minimum row gap',min(gaps))


def indexed(data, bank, gfx):
    counts = Counter()
    for mode,label in [(3,'Equipment'),(4,'Items')]:
        q = Native(data[3],b'',mode,0,0,0)
        f = Frame(data[0],b'',mode,0,0,0)
        local = Counter()
        for i in range(1,(len(bank[mode][1])-1)//3):
            cmds,_ = q.trace(gfx,bank[mode],i)
            if not cmds:
                continue
            out = f.draw(cmds)
            assert len(out)==2*len(cmds)
            for j,c in enumerate(cmds):
                pair = out[2*j:2*j+2]
                assert pair==expected(c)
                rows(c,pair)
                h = (c[5]-c[1])>>16
                local['inputs'] += 1
                local['periods'] += (c[2]&65535)==0x0e2c
                local['hyphens'] += (c[2]&65535)==0x0a11
                local['M'] += (c[2]&65535)==0x173a
                local['odd'] += h%2
                local['extended'] += h%2 and not (c[1]>>16&1)
                x,y,r,b = pair[1][1]&65535,pair[1][1]>>16,pair[1][3]&65535,pair[1][5]>>16
                assert 0<=x<r<=512 and 0<=y<b<=224,(mode,i,c)
                # Compare newly covered rows with every other glyph rectangle.
                if b>c[5]>>17:
                    for k,other in enumerate(cmds):
                        if j==k:
                            continue
                        a,z = other[1]&65535,other[3]&65535
                        t = other[1]>>17
                        end = t+(((other[5]-other[1])>>16)+1)//2
                        if a<r and x<z and t<=b-1<end:
                            local['shared_edges'] += 1
                            # 't' has a -1 bearing. Count intraline contacts separately.
                            assert abs((c[1]>>16)-(other[1]>>16))<16,(label,i,c,other)
        print(label,dict(local))
        counts.update(local)
    assert counts['inputs']==11009 and counts['M']==106
    assert counts['periods']==327 and counts['hyphens']==32
    print('Indexed totals',dict(counts))


def test(main,gfx):
    f = Frame(main,b'',0,0,0,0)
    g = gfx[0x8d3c:]
    n = 0
    for index in range(1,85):
        d = descriptor(g,index)
        for page,pal in ((8,0x2c20),(10,0x2c28)):
            d = (*d[:3],pal,*d[4:6],page)
            for y in (-8,-7,54,55,426,427):
                c = packet(d,58,y,True)[0]
                for quad in (False,True):
                    out = f.draw(packet(d,58,y,quad))
                    if not quad:
                        assert out[0]==(0xe1000000|page,)
                        out = out[1:]
                    assert out==expected(c), (index,d,c,out)
                    rows(c,out)
                    n+=1
    print(n,'descriptor probes with exact two-row steps across both Y parities and packet forms')
    for char in "Mmi1g.-":
        d = descriptor(g,CHARS[char])
        for level in range(1,129):
            for quad in (True,False):
                cmds = packet(d,41,88,quad)
                color = 0x10101*level
                cmds[-1] = (cmds[-1][0]&0xff000000|color,*cmds[-1][1:])
                c = packet(d,41,88,True)[0]
                c = (0x2c000000|color,*c[1:])
                assert f.draw(cmds)[-2:]==expected(c)
    print('1792 neutral modulation probes, steps 1 through 128, including M, m and punctuation')
    c = packet(descriptor(g,30),41,88,True)[0]
    for color in (0,0x818181,0x807f80,0x7f8080,0x80807f,0xffffff):
        assert len(f.draw([(0x2c000000|color,*c[1:])]))==1
    for state,off in ((0xe6000002,0xe6000000),(0xe6000003,0xe6000001),
                      (0xe2000001,0xe2000000),(0xe2000200,0xe2000400)):
        parts = [(state,),c,(off,),c]
        a = f.draw(parts)
        assert a==f.draw([sum(parts,())])
        assert len(a)==5 and a[1][0]==c[0] and a[-2:]==expected(c)
    assert len(f.draw([(0xe6000002,0xe2000001,0xe6000000),c]))==4
    assert len(f.draw([(0xe6000002,0xe2000001,0xe2000000),c]))==4
    for j in (3,6):
        d = list(descriptor(g,j))
        d[2]+=1
        assert len(f.draw(packet(d,41,88,True)))==1
    skew = list(c)
    skew[5]+=65536
    skew[7]+=65536
    assert len(f.draw([skew]))==1
    # Retry after the bank fills with a mask transition. No state may revive dual sampling.
    stress = [(0xe6000002,0xe6000000)]+[c]*825
    assert len(f.draw(stress))==827
    print('Tint, mask, texture-window, punctuation, scaled-cell and bank-retry guards passed')


if __name__=='__main__':
    out = Path(sys.argv[1])
    for disc in (1,2):
        patch = (out/(name(False)+str(disc)+'.bps')).read_bytes()
        print('Disc',disc,sha256(patch).hexdigest())
        data,gfx,bank = modules(patch),graphics(patch),extract(patch)
        if disc==1:
            first = data,gfx,bank
        else:
            assert first==(data,gfx,bank)
    test(data[0],gfx)
    indexed(data,bank,gfx)
    prior = Path(sys.argv[2]).read_bytes()
    assert sha256(prior).hexdigest()=='8be4c0b9eca95e79649bc4d68f258c07a4fe0a204f06200de9c4e02bbd525f03'
    compare(prior,data,bank,gfx)
