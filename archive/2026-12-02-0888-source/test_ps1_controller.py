"""Trace both native Controller pages, including dual-sample output for their actual labels."""
from hashlib import sha256
from pathlib import Path
from itertools import product
from struct import unpack_from
import sys

from test_origins import modules
from test_ps1_layout import Frame
from test_ps1_margins import box,union,area
from test_ps1_vertical import HASHES
from test_ps1_controller_disc import DIGEST
from ps1_controller import DISCS, STEM, RESTORE, restore
from test_recovery import packet
from test_ps1_pen import Pen
from native_items import QUADS, BUTTONS, run, graphics


class Controls(Pen):
    """Step both Controller pages with indexed messages and injected button state."""
    stops=(0x801e9a7c,)
    max_steps=1000000
    def start(self,r,m):
        super().start(r,m)
        self.regions+=((0x80020000,self.gfx[0xa0:0x18b4]),)
        self.gcalls=[]
        self.messages=[]
        self.rows=[]
        r[4]=self.layout
        m.update({0x800e6968:0x80020000,0x8007e9fc:self.controller,0x80071c78:self.flags,0x801f4000:BUTTONS,0x801f401c:0x80070000,0x801f3c5c:0,0x800712dc:self.width})
        m.update(dict.fromkeys(range(0xbe00,0xc010,4),0))
        m.update(dict.fromkeys(range(QUADS,QUADS+40*600,4),0))
        return 0x801e99f4
    def observe(self,pc,r,m):
        if pc==0x8004257c:
            self.gcalls.append((r[4],r[5],r[6],r[7]))
        if pc==0x801d68a8:
            self.messages.append(r[5])
        if pc==0x80022238:
            r[2]=self.mapping[r[5]] if r[4] in (0,2) else self.sticks[r[5]]
        if pc==0x801d5c04:
            self.rows.append((r[4],r[5],r[6],r[7],len(self.commands)))
        if pc==0x800113a4:
            ptr=r[5]
            assert ptr==QUADS+40*len(self.commands)
            self.commands.append(tuple(m[ptr+i] for i in range(4,40,4)))
    def go(self,layout=0,flags=0,width=0,controller=1,mapping=range(8),sticks=(0,1,0,1)):
        self.layout,self.flags,self.width,self.controller=layout,flags,width,controller
        self.mapping,self.sticks=mapping,sticks
        run(b'','',0,0,True,call=self)
        return self


def load(r2,r6,r7):
    for d in (1,2):
        old=(r2/f'Chrono_Cross_PS1_Layout_480i_R2_Disc{d}.bps').read_bytes()
        p=(r6/STEM.format(6,d)).read_bytes()
        q=(r7/STEM.format(7,d)).read_bytes()
        assert [sha256(x).hexdigest() for x in (old,p,q)]==[HASHES[d-1],DISCS[d][1],DIGEST[d]]
        fields=modules(old)[3],modules(p),graphics(p),graphics(q)
        assert graphics(old)==fields[2] and restore(fields[2])==fields[3]
        assert modules(q)==fields[1]
        if d==1:
            common=fields
        else:
            assert fields==common
    return common


def pieces(gfx,num):
    t=gfx[0x3090:]
    start=unpack_from('<H',t,10+2*num)[0]+4
    count=unpack_from('<I',t,start-4)[0]
    assert 1<=count<=22
    for i in range(start,start+12*count,12):
        yield 0x3090+i,unpack_from('<hhHHBBH',t,i)


def controller(code,gfx):
    q=Controls(code,b'',5,0,0,0)
    q.setup(gfx)
    return q


def rows(q):
    return [q.commands[row[4]:q.rows[i+1][4] if i+1<len(q.rows) else len(q.commands)]
            for i,row in enumerate(q.rows)]


def metrics(frame,q):
    out=frame.draw(q.commands)
    assert len(out)==2*len(q.commands)
    boxes=[]
    for row in rows(q):
        cells=[]
        for cmd in row:
            a,b=out[:2]
            del out[:2]
            rect=union([box(a),box(b)])
            assert rect[0]==cmd[1]&65535 and rect[1]==cmd[1]>>17
            assert rect[2]==cmd[3]&65535
            assert rect[3]==(cmd[5]>>16)+1>>1
            assert not cells or rect[0]-cells[-1][2] in (1,5)
            cells.append(rect)
        boxes.append(union(cells))
    assert not out and len(boxes)==17
    assert not any(area(a,b) for j,a in enumerate(boxes) for b in boxes[:j])
    assert all(a>=35 and c<=349 for a,b,c,d in boxes[:15])
    assert all(a>=379 and c<=477 for a,b,c,d in boxes[15:])
    return boxes


def graphics_test(frame,q,boxes,quad):
    records={}
    art=[]
    for x,y,ptr,n in q.gcalls:
        if ptr!=BUTTONS:
            assert (x,y,n) in [(48,46,3),(336,46,1)] and ptr==0x80070000
            continue
        for off,record in pieces(q.gfx,n):
            parts=packet(record,x,y,quad)
            art.extend(parts)
            if n in (65,66) and record[1]<0:
                records[off]=union([box(z) for z in frame.draw(parts) if len(z)==9])
    assert records[0x5060]==(42,39,100,44)
    assert records[0x50c4]==(227,150,239,153)
    assert records[0x507c]==(238,152,241,158)
    assert area(records[0x50c4],records[0x507c])==1
    shapes=frame.draw(art)
    for cmd in shapes:
        if len(cmd)==9:
            assert not any(area(box(cmd),rect) for rect in boxes),(box(cmd),boxes)
    combined=frame.draw(art+q.commands)
    assert combined==shapes+frame.draw(q.commands)
    return sum(4+4*len(k) for k in combined)+4


def check(r2,r6,r7):
    old,(main,_,_,code),g,rev=load(r2,r6,r7)
    # Caller and message lookup use the resident mess pointer at 0x800e6968.
    assert unpack_from('<I',code,0x801d3738-0x801d2800)==(0xac626968,)
    assert g[0x98:0x9c]==b'mess'
    f=Frame(main,b'',5,0,0,0)
    ref,a,b=controller(old,g),controller(code,g),controller(code,rev)
    changed=set()
    peak=0
    total=0
    n=0
    for field,walk,speed,on,swap in product(range(2),repeat=5):
        args=(field,walk<<9,speed<<29,on,range(8),(swap,1-swap,swap,1-swap))
        for q in (ref,a,b):
            q.go(*args)
        assert ref.gcalls==a.gcalls==b.gcalls and ref.messages==a.messages==b.messages
        assert [r[:4] for r in ref.rows]==[r[:4] for r in a.rows]==[r[:4] for r in b.rows]
        assert len(b.messages)==15 and b.messages[0]==(118 if field else 107)
        msg=iter(b.messages)
        for i,(u,v,w) in enumerate(zip(rows(ref),rows(a),rows(b))):
            assert len(u)==len(v)
            assert all(x[::2]==y[::2] and [t>>16 for t in x[1::2]]==[t>>16 for t in y[1::2]]
                       for x,y in zip(u,v))
            if i in (10,12):
                assert v==w
                continue
            idx=next(msg)
            assert (v!=w)==(idx in RESTORE)
            if v!=w:
                changed.add((field,i,idx))
        boxes=metrics(f,b)
        for quad in (True,False):
            peak=max(peak,graphics_test(f,b,boxes,quad))
        total+=len(b.commands)
        n+=1
        if not any([walk,speed,on,swap]):
            print('Battle' if field else 'Field','R6 / R7 cells',len(a.commands),len(b.commands))
            print('R6 title',metrics(f,a)[0],'R7 title',boxes[0])
            print('R7 native rectangles',boxes,flush=True)
    assert changed=={(0,0,107),(0,2,109),(0,3,110),(0,11,117),(0,14,109),(1,0,118)}
    print(n,'paired states,',total,'R7 glyph cells, one or five blank columns per adjacent cell.')
    print('Two graphic packet forms per state, no text against frame/button boxes. Peak modeled bytes',peak)
    print('Analog mark / closing parenthesis share one rectangle cell in both forms. Texture coverage unknown.')
    # Exercise all mappings in each vertical position, keeping label dispatch unchanged.
    cases=0
    for field in range(2):
        b.go(field)
        commands=b.commands
        boxes=metrics(f,b)
        for shift in range(8):
            b.go(field,mapping=[(i+shift)%8 for i in range(8)])
            assert b.commands==commands
            graphics_test(f,b,boxes,shift%2==0)
            cases+=1
    print(cases,'cyclic button layouts. Injected mappings, two animated arrow assets excluded.')
    print('Host only. Pool capacity, rasterization, input polling and return to field untested.')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
