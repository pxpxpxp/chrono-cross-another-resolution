"""Host traces of both US Elements list callers and the allocation detail panel."""
from pathlib import Path
from struct import unpack_from, pack_into
from string import ascii_letters
import sys

import numpy as np
from native_items import BUTTONS, BASE, FONT, descriptor
from cached_text import CHARS
from test_ps1_tablet import (Use, Controls, rows, Frame, INFO, DATA, NAMES, INDEX, packet,
                             convert, gaps, mask, extent, vertical, fit, grid_at,
                             table, sha256, VIDEO, load_pair, trial, tinted, components, holes, runs)
from ps1_tablet import modules, STEM
import verify_r10

PINK, WHITE, DIM = 0x7a6aa5,0x909090,0x404041
USE,ALLOC = 0x801dec7c,0x801e1e18
COPY,CONCAT = 0x80010994,0x80010834
LIMITS = (0x801e044c,0x801e03b0,0x801df7dc)
FORMAT,BOX = 0x80029684,0x801d9080
TITLES = ['@Tablet','Fireball','MagmaBomb','Magmaburst','Iceberg','GravityBlow',
          'Meteorite','@Medicine','@Antidote','@Panacea','@Ointment']
IDS = dict(CHARS,**{'@':96})


def encode(s):
    return bytes(32+IDS[c] for c in s)+b'\0'


def put(m,a,b):
    for i,v in enumerate(b):
        k = (a+i)&~3
        shift = 8*((a+i)&3)
        m[k] = (m.get(k,0)&~(255<<shift))|(v<<shift)


class ListTrace(Controls):
    stops = (0x801e2364,0x801deec4)

    def start(self,r,m):
        super().start(r,m)
        r[29] = 0xbfc0
        self.boxes,self.digits,self.widths = [],[],[]
        m.update({0x801f32ac:1,0x801f32ec:253,0x801f32f0:27,0x801f32c0:0,0x801f32c8:0,
                  0x801f3318:self.auto,0x801f36c8:0,0x801f4110:0,0x801f4114:0,
                  0x801f4128:self.skip,0x801f4130:self.selected,0x801f414c:26,
                  0x801f4148:len(self.items)+self.skip,0x801f4358:INDEX,0x801f4350:DATA,
                  0x800719ac:0,0x80057850:NAMES-0x8005783c})
        put(m,0x80071a80,encode(self.actor))
        for i in range(8):
            m[0x801f4004+i*4] = 0x800b0000+i*0x100
        for i,(name,num,count) in enumerate(self.items):
            slot = i+self.skip
            put(m,INDEX+slot*2,slot.to_bytes(2,'little'))
            put(m,0x80071760+slot*2,num.to_bytes(2,'little'))
            put(m,0x800718e0+slot,bytes([count]))
            off = 512+32*i
            put(m,NAMES+num*2,off.to_bytes(2,'little'))
            string = encode(name)
            assert len(string)<=24
            put(m,NAMES+off,string)
            m[DATA+44*num+4] = (4<<(i%6))<<8|1<<16
            m[DATA+44*num+16] = 0
        return self.path

    def instruction(self,pc):
        for stub in (*LIMITS,FORMAT,BOX,COPY,CONCAT):
            if pc in (stub,stub+4):
                return 0x03e00008 if pc==stub else 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc in LIMITS:
            r[2] = int(r[5]!=self.disabled) if pc==LIMITS[0] else 0
        elif pc in (COPY,CONCAT):
            def get(a):
                for i in range(32):
                    v = m[(a+i)&~3]>>(8*((a+i)&3))&255
                    if not v:
                        return bytes(m[(a+j)&~3]>>(8*((a+j)&3))&255 for j in range(i))
                raise AssertionError('unterminated name')
            s = (get(r[4]) if pc==CONCAT else b'')+get(r[5])
            assert len(s)<32
            put(m,r[4],s+b'\0')
            r[2] = r[4]
        elif pc==BOX:
            self.boxes.append(tuple(r[4:6]))
        elif pc==FORMAT:
            off = r[5]-BASE
            assert self.main[off:off+4]==b'%2d\0'
            put(m,r[4],b'%2d\0'%r[6])
        elif pc==0x8004257c and r[6]==FONT:
            self.digits.append((r[4],r[5],r[7],m[r[29]+24]))
        elif pc==0x801d57c4:
            self.rows.append((*r[4:8],len(self.commands)))
        if pc in (0x801e2248,0x801e1fcc,0x801deda8):
            self.widths.append(r[2])
        super().observe(pc,r,m)

    def capture(self,gfx,path,items,selected=0,auto=0,skip=0,disabled=-1,actor='Pip'):
        self.setup(gfx)
        self.path,self.items,self.selected,self.auto = path,items,selected,auto
        self.skip,self.disabled,self.actor = skip,disabled,actor
        return self.go()


def fixture(counts):
    return [(s,i+1,counts[i]) for i,s in enumerate(TITLES[:len(counts)])]


class Detail(Use):
    stops = (0x801e2978,)

    def start(self,r,m):
        super().start(r,m)
        m.update({0x801f32fc:253,0x801f3300:336,0x801f3308:0,0x801f414c:26,
                  0x801f4158:0,0x801f4120:15,0x801f4128:2,0x801f3318:0,0x801f3304:0,
                  0x801f4390:1,DATA+44:self.kind,DATA+48:self.flags+(self.color<<8)+(1<<16)})
        return 0x801e2364

    def instruction(self,pc):
        if pc in (0x801dfbdc,0x801dfbe0):
            return 0x03e00008 if pc==0x801dfbdc else 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc==0x801dfbdc:
            r[2] = 1
        super().observe(pc,r,m)

    def capture(self,gfx,layout=0,flags=64,kind=16,color=4,description='Restores HP (Small)',line2=''):
        self.kind,self.color = kind,color
        return self.trace(gfx,flags,layout,description=description,line2=line2)


def detail(code,gfx,**kw):
    return Detail(code,b'',2,0,0,0).capture(gfx,**kw)


class Help(Detail):
    def start(self,r,m):
        ip = super().start(r,m)
        m[0x801f4128] = 0
        m[0x801f4130],m[0x801f3318],m[0x801f3308] = self.state
        return ip

    def open(self,gfx,state):
        self.state = state
        return self.capture(gfx)


def both(main,cmds):
    a,b = [Frame(main,b'',mode,0,0,0).draw(cmds) for mode in (2,7)]
    assert a==b
    return a


def digits(q,gfx,y):
    result = []
    for x,top,n,gain in q.digits:
        if top==y:
            cmd, = packet(descriptor(gfx[0x8d3c:],n),x,top,True)
            result.append((0x2c000000|gain,*cmd[1:]))
    return result


def single(main,ink,cmds):
    active = both(main,cmds)
    assert len(active)==len(cmds)
    return [ink.quad(c) if c[0]==0x2c909090 else tinted(ink,c) for c in active]


def lines(q):
    # Punctuation can have its own baseline offset. Follow the encoded breaks.
    a = q.rows[0][0]-0x80020000+0xa0
    text = q.gfx[a:].split(b'\0')[0].decode('ascii')
    i = 0
    result = []
    for line in text.splitlines():
        n = len(line.replace(' ',''))
        result.append(q.commands[i:i+n])
        i += n
    assert i==len(q.commands)
    return result


def reference(stock,main,code,gfx,ink,video,out):
    img = grid_at(video,47.0).mean(2)
    frame = Frame(main,b'',2,0,0,0)
    ledger = []

    def record(key,old,new,threshold,dual=False,seen=True):
        src = [ink.quad((0x2c808080,*c[1:])) for c in old]
        if dual:
            both(main,new)
            cells = convert(frame,new,ink)
        else:
            cells = single(main,ink,new)
        match = ('',)*4
        if seen:
            match = fit(src,img*112/threshold)
            assert match[2:]==(0,0) and match[0]>.80
        x,y,end,bottom = extent(cells,1)
        assert x>=253 and end<=486 and bottom<=212
        ledger.append((key,*match,old[0][1]&65535,old[0][1]>>16,*extent(src,112),
                       new[0][1]&65535,new[0][1]>>17,*extent(cells,112),x,y,end,bottom,
                       x*1.25,y+8,end*1.25,bottom+8,min(gaps(cells,1),default='')))
        return cells

    items = [('A',1,1),('B',2,1),('@Tablet',3,1),('Fireball',4,1)]
    a,b = [ListTrace(c,b'',2,0,0,0).capture(gfx,ALLOC,items) for c in (stock,code)]
    assert a.digits==b.digits and a.widths==[79,56,60,50] and b.widths==[79,56,61,50]
    for i,key in enumerate(['remove_all','remove','tablet','fireball']):
        record(key,rows(a)[i],rows(b)[i],112 if i<2 else 140)
        if i>=2:
            y = 47+24*i
            record(key+'_count',digits(a,gfx,y),digits(b,gfx,y),112)
    for msg,state in [(71,(0,0,0)),(72,(1,0,0)),(73,(0,1,0)),(74,(1,1,0)),
                      (134,(0,0,1)),(77,(0,0,4))]:
        a,b = [Help(c,b'',2,0,0,0).open(gfx,state) for c in (stock,code)]
        assert a.messages==b.messages==[msg] and a.rows==b.rows
        prev = None
        for i,(old,new) in enumerate(zip(lines(a),lines(b),strict=True)):
            cells = record(f'msg{msg}_{i+1}',old,new,112,True,msg==71)
            assert min(gaps(cells,1))>=1
            if prev:
                assert not mask(prev,112)&mask(cells,112)
                overlap = mask(prev,1)&mask(cells,1)
                assert overlap==({(321,181)} if msg==73 and i==1 else set())
                ledger[-1] += tuple(vertical(prev,cells,l) for l in (1,112))
            prev = cells
    assert sum(r[1]!='' for r in ledger)==9
    print('Reference',len(ledger),'fields, 9 registered at 47 s, worst Dice',
          min(r[1] for r in ledger if r[1]!=''))
    table(out/'ps1-r10-allocate.csv','part dice best dx dy quadX quadY src112_x src112_y src112_end '
          'src112_bottom newQuadX newQuadY brightX brightY brightEnd brightBottom x y end bottom x640 y240 '
          'end640 bottom240 gap prevGap prevGap112',[r+('',)*(28-len(r)) for r in ledger])


def alphabet(main,code,gfx,ink,out):
    letters = []
    for start in range(0,52,6):
        chunk = ascii_letters[start:start+6]
        items = [(chunk,1,12),('A',2,2)]
        def sample(disabled):
            return ListTrace(code,b'',2,0,0,0).capture(gfx,ALLOC,items,1,skip=2,disabled=disabled)
        normal,disabled = [rows(sample(n))[0] for n in (-1,1)]
        assert all(s[2]>>16==0x2c60 for s in disabled)
        alt = both(main,disabled)
        for ch,s,(_,_,active),d,o in zip(chunk,normal,single(main,ink,normal),disabled,alt,strict=True):
            src = ink.quad(s)[2]
            assert np.array_equal(src[1::2],active)
            assert d[1]==s[1] and d[2]&65535==s[2]&65535
            # No palette for the ineligible row. Report only texture row indices.
            h = (o[5]-o[1])>>16
            span = (o[6]-(o[2]&65535))//256
            first = ((o[2]&65535)-(d[2]&65535))//256
            sampled = [first+(2*np.arange(h)*span+p*h)//(2*h) for p in (0,1)]
            assert min(sampled[0])>=0 and max(sampled[1])<len(src)
            for cut in (1,96,112,128):
                def shape(m):
                    y,x = np.where(m>=cut)
                    return int(y.min()),int(y.max()),holes(m,cut),components(m,cut)
                stems = runs(active[6]>=cut)
                if ch in 'Mm' and cut==112:
                    assert stems==3
                letters.append((ch,cut,*shape(src),*shape(active),stems,h,
                                *['/'.join(map(str,z)) for z in sampled]))
    assert len(letters)==208
    print('White at 112, changed holes',[r[0] for r in letters if r[1]==112 and r[4]!=r[8]],
          'changed components',[r[0] for r in letters if r[1]==112 and r[5]!=r[9]])
    table(out/'ps1-r10-white.csv','letter cut first last holes components first240 last240 '
          'holes240 components240 stems6 dimHeight dimEdge dimCenter',letters)


def lists(main,code,gfx,ink,out):
    results = []
    for name,path,skip,auto in [('use',USE,0,0),('scrolled',ALLOC,2,0),
                                ('manual',ALLOC,0,0),('auto',ALLOC,0,1)]:
        reserved = 2 if path==ALLOC and skip==0 else 0
        seen = set()
        for sel in range(11):
            counts = [(9*sel+i-reserved)%100 for i in range(11)]
            q = ListTrace(code,b'',2,0,0,0).capture(gfx,path,fixture(counts),sel,auto,skip)
            assert len(q.rows)==len(q.widths)==11
            if reserved:
                origin = 287 if auto else 443
                assert [(x,y) for x,y,_,_ in q.gcalls[1:3]]==[(origin,49),(origin,73)]
            prev = None
            for i,(row,w,cmds) in enumerate(zip(q.rows,q.widths,rows(q))):
                _,x,y,gain,_ = row
                assert x==301+(128-w)//2 and y==47+i*24
                assert gain==(PINK if i==sel else WHITE)
                cells = single(main,ink,cmds)
                l,t,r,b = extent(cells,1)
                assert l>=275 and r<=449 and min(gaps(cells,1))>=1
                qty = digits(q,gfx,y)
                dg = spacing = wall = count = ''
                if i>=reserved:
                    count = counts[i]
                    seen.add(count)
                    assert qty[0][1]&65535==457 and all(s[0]==0x2c000000|gain for s in qty)
                    assert [n-8 for _,v,n,_ in q.digits if y==v]==list(map(int,str(count)))
                    numbers = single(main,ink,qty)
                    dg = min(gaps(numbers,1),default='')
                    assert dg=='' or dg>=1
                    spacing = extent(numbers,1)[0]-r
                    wall = 486-extent(numbers,1)[2]
                    assert min(spacing,wall)>=1
                    cells.extend(numbers)
                else:
                    assert not qty and (l>287 if auto else r<=443)
                gap = vertical(prev,cells,1) if prev else ''
                assert gap=='' or gap>=1
                prev = cells
                results.append((name,sel,i,x,y,w,l,t,r,b,count,dg,spacing,wall,gap))
        assert seen==set(range(100 if not reserved else 99))
    for path in ['use','scrolled','manual','auto']:
        subset = [r[11:] for r in results if r[0]==path]
        print(path,len(subset),'min digit, name-count, wall, row gaps',
              [min(x for x in col if x!='') for col in zip(*subset)])
    table(out/'ps1-r10-lists.csv','route selection index penX penY width x y end bottom count '
          'digitGap nameToCount wall prevGap',results)

    # Probe the separate name construction route, including the three-letter prefix.
    stress = []
    for num in (199,200,201):
        for n in range(6,17):
            q = ListTrace(code,b'',2,0,0,0).capture(gfx,ALLOC,[('M'*n,num,99)],skip=2,actor='MMMMM')
            assert len(q.commands)==n+4
            cells = single(main,ink,q.commands)
            nums = single(main,ink,digits(q,gfx,47))
            l,_,r,_ = extent(cells,1)
            stress.append((num,n,q.widths[0],l,r,l-275,449-r,457-r,len(mask(cells,1)&mask(nums,1))))
    print('Prefix stress, first fixture with shared quantity pixels',next(r for r in stress if r[-1]))
    table(out/'ps1-r10-prefix.csv','id suffixMs width x end left right toCount shared',stress)


def probe(code,kind):
    # Host experiment only. Never change the pinned BPS streams.
    site,word = ((0x801e2760,0x26e60012) if kind==16 else (0x801e26f8,0x26f10012))
    v = bytearray(code)
    assert unpack_from('<I',v,site-BASE)==(word,)
    pack_into('<I',v,site-BASE,word-2)
    return bytes(v)


def info(main,code,gfx,ink,out):
    frame = Frame(main,b'',2,0,0,0)
    header = []
    for x in (297,325):
        for i in range(10):
            cmd, = packet(descriptor(gfx[0x8d3c:],8+i),x,344,True)
            header.extend(convert(frame,[cmd],ink))
    for y,index in [(342,1),(348,2)]:
        cmd, = packet(descriptor(gfx[0x2aa8:],index),313,y,True)
        single_cmd, = both(main,[cmd])
        header.append(ink.art(single_cmd,suji_origin=(832,0)))
    records = []
    for kind,colors in [(16,[4]),(0x80000000,[4,8,16,32,64,128])]:
        moved = probe(code,kind)
        for f in (0,4,16,128,144,192,208):
            for color in colors:
                for label,c in [('R10',code),('up1',moved)]:
                    states = [detail(c,gfx,flags=f,kind=kind,layout=i,color=color,line2='gypqj Mmt')
                              for i in (0,1,2)]
                    q = states[0]
                    assert all((z.messages,z.commands,z.gcalls)==(q.messages,q.commands,q.gcalls)
                               for z in states[1:])
                    assert q.messages[0]==(163 if kind==16 else 164)
                    assert q.gcalls==[(297,344,FONT,9),(313,342,0x800a0000,1),
                                      (313,348,0x800a0000,2),(325,344,FONT,8)]
                    if label=='R10':
                        before = q
                    else:
                        assert q.messages==before.messages and q.gcalls==before.gcalls
                        for j,(src,dst) in enumerate(zip(rows(before),rows(q),strict=True)):
                            delta = 2<<16 if 2<=j<len(q.rows)-2 else 0
                            for p,v in zip(src,dst,strict=True):
                                assert p[::2]==v[::2] and all(a-b==delta for a,b in zip(p[1::2],v[1::2]))
                    both(main,q.commands)
                    a = [convert(frame,cmds,ink) for cmds in rows(q)]
                    top = header+a[-2]+a[-1]
                    tag = sum(a[2:-2],[])
                    desc,tail = a[:2]
                    assert extent(tail,1)[3]<=212 and extent(tag,1)[2]<=486
                    result = []
                    for cut in (1,112):
                        for upper,lower in [(top,tag),(tag,desc),(desc,tail)]:
                            result.extend((vertical(upper,lower,cut),len(mask(upper,cut)&mask(lower,cut))))
                    records.append((q.messages[0],q.messages[1] if kind!=16 else '',q.messages[-1],
                                    f,label,*extent(tag,1),*result))
    table(out/'ps1-r10-details.csv','tag suffix target flags trial x y end bottom headerGap '
          'headerOverlap descGap descOverlap tailGap tailOverlap headerGap112 headerOverlap112 '
          'descGap112 descOverlap112 tailGap112 tailOverlap112',records)
    for tag in [163,164]:
        for version in ['R10','up1']:
            sample = [r[9:] for r in records if r[0]==tag and r[4]==version]
            minima = list(map(min,zip(*(r[::2] for r in sample))))
            overlaps = list(map(max,zip(*(r[1::2] for r in sample))))
            print(tag,version,len(sample),'min gaps',minima,'max shared',overlaps,
                  'bright header conflicts',sum(r[7]>0 for r in sample))
            if tag==163 and version=='up1':
                assert minima[3:]==[1,1,1] and max(overlaps)==0
            if tag==164 and version=='up1':
                assert overlaps[3]>0


def horizontal(stock,main,code,gfx,ink,out):
    frame = Frame(main,b'',2,0,0,0)
    sample = []
    for f in (0,4,16,128,144,192,208):
        for color in (4,8,16,32,64,128):
            def render(c):
                return detail(c,gfx,flags=f,kind=0x80000000,color=color)
            q = render(code)
            lead,suffix,_,target = rows(q)[2:]
            a,b,t = [convert(frame,cm,ink) for cm in (lead,suffix,target)]
            assert q.rows[3][1]==401 and q.rows[-1][1]==345
            if f==0 and color in (16,128):
                old = render(stock)
                assert old.rows[3][1]==400 and old.rows[-1][1]==345
                old_suffix,_,old_target = rows(old)[3:]
                ref,new = [[ink.quad(c) for c in cm] for cm in (old_suffix,old_target)]
                overlap = mask(ref,112)&mask(new,112)
                assert overlap=={(410,362),(411,363)}
                assert mask(b,112)&mask(t,112)==mask([b[1]],112)&mask([t[-1]],112)=={(411,181)}
                print('Single Ally',q.messages[1],'R2 native',sorted(overlap),'R10 active (411,181)')
            sample.append((q.messages[-1],a+b,t))

    # The same addiu sets all seven target positions. Only search positions
    # here, without editing the overlay or pretending individual Xs are free.
    assert unpack_from('<I',code,0x801e28c0-BASE)==(0x2456005c,)
    ledger = []
    for dx in range(-7,8):
        for message in range(155,162):
            gaps_for_colors = []
            for idx,tag,target in sample:
                if idx!=message:
                    continue
                moved = [(x+dx,y,m) for x,y,m in target]
                assert extent(moved,1)[2]<=486
                gaps_for_colors.append([vertical(moved,tag,cut) for cut in (1,112)])
            assert len(gaps_for_colors)==6
            faint,bright = zip(*gaps_for_colors)
            ledger.append((dx,message,min(faint),min(bright),sum(x<0 for x in bright)))
        assert min(r[3] for r in ledger[-7:])<1
    assert [d for d,n,low,_,_ in ledger if n==158 and low>=1]==[-6,-5,-4,4]
    print('No common X within +/-7 retains a blank bright row on all seven targets')
    table(out/'ps1-r10-targets.csv','dx target minGap minGap112 conflicts112',ledger)


if __name__=='__main__':
    from native_items import graphics
    from ps1_margins import parse,source_sector

    r2,r9,r10,video,out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    stock,main,prior,gfx,ink = load_pair(r2,r9)
    code = trial(prior)
    for d in (1,2):
        p = (r10/STEM.format(10,d)).read_bytes()
        assert sha256(p).hexdigest()==verify_r10.DISCS[d][1]
        m = modules(p)
        assert m[0]==main and m[3]==code and graphics(p)==gfx
        copies = [(i*2352+16,2336,2,960*2352+16) for i in (970,5151)]
        assert [op[:4] for op in parse(p)[3] if op[0] in {t[0] for t in copies}]==copies
        print('R10 US disc',d,'pinned. Allocation immediate in direct copies from 960.')
    print('Inferred 960 body SHA256',sha256(source_sector(code[31*2048:32*2048],[])[16:]).hexdigest())
    reference(stock,main,code,gfx,ink,video,out)
    alphabet(main,code,gfx,ink,out)
    lists(main,code,gfx,ink,out)
    info(main,code,gfx,ink,out)
    horizontal(stock,main,code,gfx,ink,out)
    print('PASS host fixtures and archive only. No clean discs, live emulator or hardware.')
