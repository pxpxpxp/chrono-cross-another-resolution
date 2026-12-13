"""Reproduce the roster index limits from the US input handlers. No live game state."""
from collections import deque
from pathlib import Path
import sys

from test_ps1_roster import (Roster, PARTY, BUTTONS, VISIBLE, DRAW, Frame, draws, run, pieces,
                             packet, extent, mask, fit, load_pair, grid_at, VIDEO, sha256, table)
from test_ps1_controller import Controls, rows
from test_ps1_native_ink import convert, gaps, pair_gap
from native_items import Native, QUADS

UP,DOWN = 0x1000,0x4000
BACK,NEXT,SOUND = 0x800dc5b0,0x800dc4fc,0x801d9220
TOP = {17:0x801f3260,12:0x801f4380}
ROW = {17:0x801f3264,12:0x801f4138}
READY = {17:0x801f4120,12:0x801f4384}
TARGET = 0x8006ebc8+11748


class Move(Native):
    stops = (0x801daccc,0x801de5dc)

    def instruction(self,pc):
        for entry in (BACK,NEXT,SOUND):
            if pc in (entry,entry+4):
                return 0x03e00008 if pc==entry else 0
        return super().instruction(pc)

    def start(self,r,m):
        n = self.n
        m.update({TOP[n]:self.top,ROW[n]:self.row,READY[n]:self.ready,0x801f4110:2,
                  0x8007e9ec:self.key<<16,TARGET:0xfffffffe})
        self.state,self.events = m,[]
        r[16] = 0x801f4100
        if n==12:
            return 0x801de190
        r[2] = 0x80080000
        return 0x801daba4

    def observe(self,pc,r,m):
        if pc in (BACK,NEXT,SOUND):
            self.events.append(pc)

    def step(self,n,top,row,key,ready):
        self.n,self.top,self.row,self.key,self.ready = n,top,row,key,ready
        run(b'','',0,0,True,call=self)
        m = self.state
        pos = m[TOP[n]],m[ROW[n]]
        if n==12:
            assert m[TARGET]==0xffffff00+sum(pos)
        return pos


def walk(code,n):
    move = Move(code,b'',0,0,0,0)
    seen,queue,examples = {(0,0)},deque([(0,0)]),{}
    while queue:
        top,row = queue.popleft()
        if row==n-1:
            examples[top] = row
        for key,delta in [(UP,-1),(DOWN,1),(0,0)]:
            new = move.step(n,top,row,key,n)
            edge = row+delta
            expected = min(44-n,max(0,top+(-1 if edge<0 else int(edge>=n))))
            assert new==(expected,min(n-1,max(0,edge)))
            event = [] if top==expected else [NEXT if top<expected else BACK]
            assert move.events==([SOUND] if key else [])+event
            assert move.state[READY[n]]==(0 if event else n)
            if new not in seen:
                seen.add(new)
                queue.append(new)
    assert len(seen)==n*(45-n) and sorted(examples)==list(range(45-n))
    print(n,'slots',len(seen),'states',3*len(seen),'ready edges')
    return sorted(examples)


class Window(Roster):
    def start(self,r,m):
        super().start(r,m)
        r[4:6] = [8,167 if self.short else 32]
        m.update({TOP[self.n]:self.top,ROW[self.n]:self.n-1,0x801f401c:0x80070000,
                  0x801f3268:0,0x801f31cc:0x100a0})
        self.arrows,self.headers,self.ptrs = [],[],[]
        return 0x801dddfc if self.short else 0x801d9700

    def instruction(self,pc):
        if pc in (0x800dde50,0x801d6974):
            return 0x03e00008
        if pc in (0x800dde54,0x801d6978):
            return 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc==VISIBLE:
            assert r[4]==len(self.seen)+self.top
            self.seen.append(len(self.seen))
            r[2] = int(self.roster[r[4]] is not None)
        elif pc==0x800dde50:
            self.arrows.append(tuple(r[4:8]))
        elif pc==DRAW and not self.seen:
            self.headers.append((r[4],r[5],r[7]))
        elif pc==0x801d57c4:
            self.ptrs.append(r[4])
        else:
            super().observe(pc,r,m)

    def window(self,gfx,n,top):
        self.n,self.top = n,top
        # Keep captured IDs fixed. Extra test IDs exercise both bytes of the HP field.
        roster = PARTY+[('Mmtg',450+i,950+i) for i in range(17,44)]
        self.go(gfx,n==12,False,roster)
        assert self.seen==list(range(n))
        assert self.ptrs==[0x800719b0+16*i for i in range(top,top+n) if roster[i]]
        assert self.headers[0]==(8,167 if self.short else 32,143 if self.short else 141)
        expected = []
        if top+n<44:
            expected.append((237,394 if self.short else 354,0,1))
        if top:
            expected.append((237,185 if self.short else 50,1,0))
        assert self.arrows==expected
        self.roster = roster[top:top+n]
        return self


class Actions(Controls):
    stops = (0x801da788,)

    def start(self,r,m):
        super().start(r,m)
        r[22],r[23] = 32,8
        m.update({0x801f4108:self.layout,0x801f40fc:self.flags+(self.choice<<16),
                  0x801f3264:16,0x801f31cc:0x100a0})
        self.pointers = []
        return 0x801da4f4

    def instruction(self,pc):
        if pc in (0x801d6974,0x801d6978):
            return 0x03e00008 if pc==0x801d6974 else 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc==0x801d6974:
            self.pointers.append(tuple(r[4:7]))
        super().observe(pc,r,m)

    def show(self,gfx,layout,confirm,button):
        self.setup(gfx)
        self.choice = confirm-1 if confirm else 0
        mapping = [button,1,2,(button+3)%8,4,5,6,7]
        return self.go(layout,int(bool(confirm)),mapping=mapping)


def roster_test(main,code,gfx,ink,out):
    data = []
    frame = Frame(main,b'',0,0,0,0)
    for n in (17,12):
        panel,y = (141,32) if n==17 else (143,167)
        border = [ink.art(c) for _,d in pieces(gfx,panel) for c in frame.draw(packet(d,8,y,True))]
        borders = [mask(border,k) for k in (1,112)]
        for top in walk(code,n):
            q = Window(code,b'',0,0,0,0).window(gfx,n,top)
            # Check every requested HP pair against the absolute record address.
            assert q.formats==[(i,v) for i,row in enumerate(q.roster) if row for v in row[1:]]
            last = n-1
            q.seen = [last]
            i,fields = next(draws(q,gfx,frame,ink))
            cells = fields['name'][1]
            hits = [len(b&mask(cells,k)) for b,k in zip(borders,(1,112))]
            index = top+i
            data.append((n,top,index,'archive_order' if index<17 else 'synthetic',
                         q.roster[i][0],*extent(cells,112),*hits))
    observed = [r for r in data if r[3]=='archive_order']
    assert len(data)==61 and len(observed)==7
    assert [(r[0],r[1],r[4],r[-2],r[-1]) for r in observed if r[-2]]==[(12,2,'Razzly',4,1),(12,3,'Zappa',6,0)]
    print('Recorded order at bottom',[(r[0],r[4],*r[-2:]) for r in observed])
    table(out/'ps1-r9-scroll.csv','slots top index name_basis name x y end bottom hits1 hits112',data)


def actions_test(stock,main,code,gfx,ink,image,out):
    data = []
    frame = Frame(main,b'',0,0,0,0)
    for layout,confirm in [(0,0),(1,0),(2,0),(1,1),(1,2),(2,1),(2,2)]:
        for button in (range(8) if not confirm else [-1]):
            old,new = [Actions(c,b'',0,0,0,0).show(gfx,layout,confirm,button) for c in (stock,code)]
            assert old.pointers==new.pointers and old.gcalls==new.gcalls
            assert new.pointers==([(0,362,0),(56+80*(confirm-1),412,1)] if confirm else [(0,362,1)])
            assert new.messages==([] if confirm else [129]+([129+layout] if layout else []))
            for i,(p,q) in enumerate(zip(rows(old),rows(new),strict=True)):
                raw = [ink.quad(c) for c in p]
                cells = convert(frame,q,ink)
                a,b,r,z = extent(cells,1)
                gap = min(gaps(cells,1))
                assert gap>0 and r<237 and z<224
                score,art_score,spacing = '','',''
                if not confirm:
                    x,y,k,v = new.gcalls[i]
                    assert (x,y,k,v)==(16,386+i*24,BUTTONS,124+(button+3*i)%8)
                    desc = next(pieces(gfx,v))[1]
                    src, = packet(desc,x,y,True)
                    cmd, = frame.draw([src])
                    icon = ink.art(cmd)
                    spacing = pair_gap(icon,cells[0],1)
                    assert spacing>=4
                    if layout==0 and v==125:
                        score,_,dx,dy = fit(raw,image)
                        art_score,_,u,w = fit([ink.art(src)],image)
                        assert (dx,dy,u,w)==(0,0,0,0) and score>.92 and art_score>.97
                data.append((layout,confirm,button,('confirm','yes','no')[i] if confirm else new.messages[i],
                             *extent(raw,1),a,b,r,z,a*1.25,b+8,r*1.25,z+8,gap,spacing,score,art_score))
    print('Footer comparisons',len(data),'min letter gap',min(t[-4] for t in data),
          'min icon gap',min(t[-3] for t in data if t[-3]!=''))
    table(out/'ps1-r9-actions.csv','layout prompt button record src_x src_y src_end src_bottom '
          'x y end bottom x640 y240 end640 bottom240 letters icon dice icon_dice',data)



if __name__=='__main__':
    r2,r9,video,out = map(Path,sys.argv[1:])
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    out.mkdir(exist_ok=True)
    args = load_pair(r2,r9)
    roster_test(*args[1:],out)
    actions_test(*args,grid_at(video,175.5).mean(2),out)
