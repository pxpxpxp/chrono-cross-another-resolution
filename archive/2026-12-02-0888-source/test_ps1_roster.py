"""R9 roster. Run both US name and HP loops, including the indexed name pen."""
from pathlib import Path
from functools import lru_cache
from string import ascii_letters
from hashlib import sha256
import sys

import numpy as np
from native_items import BUTTONS, QUADS, descriptor, run, BASE
from test_ps1_pen import Pen
from test_ps1_controller import pieces
from test_ps1_native_ink import CHARS, Frame, extent, pair_gap, gaps, convert, VIDEO, table
from test_ps1_contrast import load_pair, grid_at
from test_recovery import packet

# Original left pane, 175.5 seconds. The empty third row is deliberate.
PARTY = [('Serge',547,547), ('Kid',486,486), None, ('Norris',339,452),
         ('Nikki',468,468), ('Viper',485,485), ('Riddel',446,446), ('Karsh',523,523),
         ('Zoah',540,540), ('Marcy',449,449), ('Korcha',492,492), ('Luccia',377,426),
         ('Poshul',482,544), ('Razzly',426,426), ('Zappa',451,451), ('Orcha',509,509),
         ('Radius',457,457)]
DELTA = 0x46d0
VISIBLE, FORMAT, DRAW = 0x800dca30,0x80029684,0x8004257c


class Roster(Pen):
    stops = (0x801d99a0,0x801d99a0+DELTA)
    max_steps = 500000

    def start(self,r,m):
        super().start(r,m)
        self.regions += ((BASE,self.main),)
        self.seen,self.sprites,self.formats = [],[],[]
        r[16],r[18],r[21],r[22] = 0x801f0000,0x80080000,8,167 if self.short else 32
        m.update({0x801f3260:0,0x801f4380:0,0x801f4000:BUTTONS,0x8006ebc8:self.alt<<12})
        m.update(dict.fromkeys(range(0xc000,0xc040,4),0))
        for i,row in enumerate(self.roster):
            if row is None:
                continue
            name,hp,maximum = row
            # Synthetic character table and encoded names at the observed strides.
            base = 0x8006ebc8+i*204
            m[base+184] = hp
            m[base+20] = maximum<<16
            s = bytes(32+CHARS[c] for c in name)
            assert 0<len(s)<16
            for j in range(0,16,4):
                m[0x800719b0+16*i+j] = int.from_bytes(s[j:j+4],'little')
        return 0x801d9820+(DELTA if self.short else 0)

    def instruction(self,pc):
        for target in (VISIBLE,FORMAT):
            if pc in (target,target+4):
                return 0x03e00008 if pc==target else 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc==VISIBLE:
            assert r[4]==len(self.seen)
            self.seen.append(r[4])
            r[2] = int(self.roster[r[4]] is not None)
        if pc==FORMAT:
            p = r[5]-BASE
            assert self.main[p:p+4]==b'%3d\0'
            self.formats.append((r[17],r[6]))
            m[r[4]] = int.from_bytes(b'%3d'%r[6],'little')
        if pc==DRAW:
            assert r[6]==BUTTONS
            self.sprites.append((len(self.seen)-1,r[4],r[5],r[7]))
        if pc==0x800113a4:
            addr = r[5]
            assert addr==QUADS+40*len(self.commands)
            self.commands.append((len(self.seen)-1,tuple(m[addr+i] for i in range(4,40,4))))

    def go(self,gfx,short=False,alt=False,roster=PARTY):
        self.setup(gfx)
        self.alt,self.short,self.roster = alt,short,roster
        run(b'','',0,0,True,call=self)
        return self


def draws(q,gfx,frame,ink,pre_r5=False):
    for slot in q.seen:
        row = q.roster[slot]
        names = [c for i,c in q.commands if i==slot]
        nums = [(x,y,n) for i,x,y,n in q.sprites if i==slot]
        values = [v for i,v in q.formats if i==slot]
        if row is None:
            assert not (nums or names or values)
            continue
        word,hp,maximum = row
        if q.alt and not slot:
            word = 'Lynx'
        assert values==[hp,maximum] and len(names)==len(word)
        base = (175 if q.short else 40)+20*slot
        assert names[0][1]==(base<<16)+24-int(pre_r5 and word.startswith("t"))
        assert nums.pop(0)==(124,base+2,142)
        pairs = {'name':([ink.quad(c) for c in names],convert(frame,names,ink))}
        slash,hplabel = [d for _,d in pieces(gfx,142)]
        for key,d in [('HP',hplabel),('slash',slash)]:
            pairs[key] = [(124,base+2,d)]
        for key,x,val in [('hp_now',152,hp),('hp_max',200,maximum)]:
            pairs[key] = []
            for col,ch in enumerate('%3d'%val):
                if ch==' ':
                    continue
                a,b,n = nums.pop(0)
                assert (a,b,n)==(x+12*col,base+2,9+int(ch))
                pairs[key].append((a,b,descriptor(gfx[0x3090:],n)))
        assert not nums
        for key in ('HP','hp_now','slash','hp_max'):
            old,new = [],[]
            for x,y,d in pairs[key]:
                cmd, = packet(d,x,y,True)
                out = frame.draw([cmd])
                assert len(out)==2 and out==frame.draw(packet(d,x,y,False))[-2:]
                old.append(ink.art(cmd))
                u,v,m = ink.art(out[0])
                a,b,over = ink.art(out[1])
                assert (u,v)==(a,b) and m.shape==over.shape
                new.append((u,v,np.where(over,over,m)))
            pairs[key] = old,new
        yield slot,pairs


def fit(cells,image):
    # No background pixels outside the traced quads enter the score.
    def score(dx,dy):
        both = total = 0
        for x,y,m in cells:
            a = m>=112
            b = image[y+dy:y+dy+len(m),x+dx:x+dx+m.shape[1]]>=112
            both += int((a&b).sum())
            total += int(a.sum()+b.sum())
        return round(2*both/total,4)
    best,_,i,j = max((score(i,j),-abs(i)-abs(j),i,j) for i in range(-2,3) for j in range(-2,3))
    return score(0,0),best,i,j


def vertical(old,new,cut):
    def turn(cell):
        x,y,m = cell
        return y,x,m.T
    return min(d for a in old for b in new if (d:=pair_gap(turn(a),turn(b),cut)) is not None)


def test(stock,main,code,gfx,ink,video,out):
    image = grid_at(video,175.5).mean(2)
    ledger,lines = [],[]
    for short in (False,True):
        layout = 12 if short else 17
        panel = 143 if short else 141
        frame = Frame(main,b'',0,0,0,0)
        y = 167 if short else 32
        walls = [c for _,d in pieces(gfx,panel) for c in frame.draw(packet(d,8,y,True))]
        top = max(c[5]>>16 for c in walls if c[1]>>16<y//2+4 and c[3]-c[1]>32)
        bottom = min(c[1]>>16 for c in walls if c[1]>>16>y//2+layout*10)
        right = min(c[1]&65535 for c in walls if c[1]&65535>236)
        assert (top,bottom,right)==((86,206,237) if short else (19,188,237))
        prior = Roster(stock,b'',0,0,0,0).go(gfx,short)
        live = Roster(code,b'',0,0,0,0).go(gfx,short)
        assert live.seen==list(range(layout)) and live.sprites==prior.sprites
        before = dict(draws(prior,gfx,frame,ink,pre_r5=True))
        previous = None
        for slot,pairs in draws(live,gfx,frame,ink):
            names,hp,now,slash,maximum = [pairs[k][1] for k in ('name','HP','hp_now','slash','hp_max')]
            native = before[slot]['name'][0]
            vector = []
            for cut in (1,112):
                if previous:
                    prev_old,prev_new = previous
                    v,w = vertical(prev_old,native,cut),vertical(prev_new,names,cut)
                    assert min(v,w)>=0
                else:
                    v,w = '',''
                vector.extend([v,w])
            previous = native,names
            bounds = extent(names+hp+now+slash+maximum,1)
            assert bounds[1]>=top and bounds[3]<=bottom and bounds[2]<=right
            for key in ('name','HP','hp_now','slash','hp_max'):
                src = before[slot][key][0]
                dst = pairs[key][1]
                a,b,r,z = extent(dst,112)
                score = ('','','','') if short else fit(src,image)
                ledger.append((layout,slot,key,*score,*extent(src,112),a,b,r,z,a*1.25,b+8,r*1.25,z+8))
            metrics = [min(gaps(names,1)),pair_gap(names[-1],hp[0],1),
                       pair_gap(hp[0],now[0],1),pair_gap(now[-1],slash[0],1),
                       pair_gap(slash[0],maximum[0],1),right-bounds[2]]
            assert min(metrics)>=1
            lines.append((layout,slot,*metrics,*vector,bounds[1]-top,bottom-bounds[3]))
    assert len(ledger)==135 and all(r[3]>.85 and r[5:7]==(0,0) for r in ledger if r[0]==17)
    assert all(r[11]!=0 for r in lines)
    print('Matched components',len([r for r in ledger if r[0]==17]),'minimum Dice',
          min(r[3] for r in ledger if r[0]==17),'shifted optima',[(r[:7]) for r in ledger if r[5] or r[6]])
    print('Rows',len(lines),'minima',list(map(min,zip(*(r[2:8] for r in lines)))))
    print('Vertical contacts',[(r[0],r[1],r[8:12]) for r in lines if 0 in r[8:12]])
    table(out/'ps1-r9-roster.csv','slots slot part dice best dx dy src_x src_y src_end src_bottom '
          'x y end bottom x640 y240 end640 bottom240',ledger)
    table(out/'ps1-r9-roster-gaps.csv','slots slot letters name_hp hp_now now_slash slash_max right '
          'native_v active_v native_v112 active_v112 top bottom',lines)



def stress(stock,main,code,gfx,ink,out):
    fixture = [(('Mmtgyj','WWWWWW','MMMMMM','mmmmmm','tttttt','XjJpqy')[i%6],
                (0,5,82,555)[i%4],(9,67,999,999)[i%4]) for i in range(17)]
    results = []
    for short in (False,True):
        for alt in (False,True):
            fr = Frame(main,b'',0,0,0,0)
            q = Roster(code,b'',0,0,0,0).go(gfx,short,alt,fixture)
            assert q.seen==list(range(12 if short else 17))
            above = None
            for i,fields in draws(q,gfx,fr,ink):
                name = 'Lynx' if alt and i==0 else fixture[i][0]
                letters,hp,now,slash,maximum = [fields[k][1] for k in ('name','HP','hp_now','slash','hp_max')]
                for ch,(x,y,m) in zip(name,letters):
                    assert y==(87 if short else 20)+10*i
                    if ch in 'Mm':
                        row = m[6]>=112
                        assert np.count_nonzero(row & ~np.r_[False,row[:-1]])==3
                gap = [min(gaps(letters,1)),pair_gap(letters[-1],hp[0],1),
                       pair_gap(hp[0],now[0],1),pair_gap(now[-1],slash[0],1),
                       pair_gap(slash[0],maximum[0],1),237-extent(maximum,1)[2]]
                assert min(gap)>0
                v = [vertical(above,letters,k) for k in (1,112)] if above else ['','']
                assert not above or min(v)>=0
                results.append((len(q.seen),int(alt),i,name,*fixture[i][1:],*gap,*v))
                above = letters
    print('Synthetic rows',len(results),'min gaps',list(map(min,zip(*(r[6:12] for r in results)))),
          'rows touching above at 112',sum(r[-1]==0 for r in results))
    table(out/'ps1-r9-roster-stress.csv','slots alternate slot fixture hp maximum letters name_hp hp_now '
          'now_slash slash_max right vertical vertical112',results)


# List 141 has a pair of overlapping short lower walls. In 143 the final
# left wall is long. Slide only these pieces, corners and horizontal rules.
BOTTOM = {141:(0x6b4c,0x6bdc,0x6be8,0x6bf4,0x6c00,0x6c0c),
          143:(0x6c44,0x6c50,0x6c5c,0x6c68,0x6c74,0x6c80)}


def mask(cells,level):
    return {(x+int(i),y+int(j)) for x,y,m in cells for j,i in zip(*np.where(m>=level))}


def verify_margin(stock,main,code,gfx,ink,out):
    frame = Frame(main,b'',0,0,0,0)
    @lru_cache(None)
    def commands(d,x,y):
        a = frame.draw(packet(d,x,y,True))
        b = frame.draw(packet(d,x,y,False))
        assert a==[c for c in b if len(c)==9]
        return a

    def art(d,x,y,phase):
        group = commands(d,x,y)
        a,b,g = ink.art(group[0],phase)
        for q in group[1:]:
            u,v,h = ink.art(q,phase)
            assert (u,v)==(a,b) and g.shape==h.shape
            g = np.where(h,h,g)
        return a,b,g

    # First action row at 0x801da534..0x801da58c. Button mapping injected.
    assert [int.from_bytes(code[p-0x801d2800:p-0x801d2800+4],'little') for p in
            (0x801da530,0x801da538,0x801da54c,0x801da580)]==[
                0x26f20008,0x26c50162,0x2447007c,0x26c60164]
    footer = min(extent([art(next(pieces(gfx,k))[1],16,386,phase)],1)[1]
                 for k in range(124,132) for phase in (0,1))
    assert footer==193
    choices,details = [],[]
    for short,panel,y,slots in ((False,141,32,17),(True,143,167,12)):
        records = list(pieces(gfx,panel))
        assert len([d for off,d in records if off in BOTTOM[panel]])==6
        samples = []
        for label in [s[0] for s in PARTY if s]+list(ascii_letters):
            # Place one name in the last visible slot. This exercises a
            # controlled visibility table, not an observed scroll position.
            q = Roster(code,b'',0,0,0,0).go(gfx,short,False,[None]*(slots-1)+[(label,888,999)])
            _,fields = next(draws(q,gfx,frame,ink))
            prior = Roster(stock,b'',0,0,0,0).go(gfx,short,False,q.roster)
            _,old_fields = next(draws(prior,gfx,frame,ink,pre_r5=True))
            original,active = old_fields['name'][0],fields['name'][1]
            assert extent(active,1)[0]>=24 and extent(active,1)[2]<104
            samples.append((label,original,active))
        rules = [d for _,d in records if d[1]>200 and d[4]==128]
        native_line = [ink.art(packet(d,8,y,True)[0]) for d in rules]
        for level in (1,112):
            native = mask(native_line,level)
            baseline = []
            for label,original,active in samples:
                raw = mask(original,level)
                lit = mask(active,level)
                baseline.append((label,len(raw&native),min(y for x,y in native)-max(y for x,y in raw)-1,lit))
            for move in range(9):
                for phase in (0,1):
                    cells = [art(d,8,y+(move if off in BOTTOM[panel] else 0),phase) for off,d in records]
                    support = mask(cells,level)
                    line = mask([art(d,8,y+move,phase) for d in rules],level)
                    start,stop = min(b for a,b in line),max(b for a,b in line)+1
                    assert all((x,start) in line for x in range(24,104))
                    # Check that shifting the partial wall leaves no open seam.
                    for x in (9,238):
                        assert all((x,b) in support for b in range(y//2+6,start))
                    left = min(b for x,b in support if x==14 and b>start-4)
                    right = min(b for x,b in support if x==233 and b>start-4)
                    assert left==right
                    hits,clear = [],[]
                    for label,old,old_gap,lit in baseline:
                        overlap = len(lit&support)
                        gap = start-max(b for a,b in lit)-1
                        hits.append(overlap)
                        clear.append(gap)
                        if move==phase==0:
                            details.append((slots,level,label,old,old_gap,overlap,gap))
                    choices.append((slots,level,move,phase,start,stop,stop-start,left-start,
                                    sum(v>0 for v in hits[:16]),sum(v>0 for v in hits[16:]),
                                    min(clear),'' if short else footer-stop))
            print('Last slot',slots,level,'overlap in names / single letters',
                  [(c[2],c[8],c[9]) for c in choices if c[0:2]==(slots,level) and c[3]==0][:7])
    assert len(details)==272 and len(choices)==72
    for slots,level,move,phase,top,bottom,thickness,corner,names,letters,gap,footer_gap in choices:
        if move==0 and level==112:
            assert (names,letters,gap)==((5,5,-2) if slots==17 else (3,2,-1))
        if move==(5 if slots==17 else 4):
            assert (names,letters,gap)==(0,0,1)
            assert slots==12 or (footer_gap,thickness,corner)==(1,1,-1)
    assert not any(c[0]==17 and c[6]==2 and c[7]==0 and c[10]>0 and c[11]>0 for c in choices)
    table(out/'ps1-r9-bottom.csv','slots level probe original_hits original_gap active_hits active_gap',details)
    table(out/'ps1-r9-extensions.csv','slots level shift phase top bottom thickness corner_delta '
          'names_hit letters_hit gap footer',choices)


if __name__=='__main__':
    r2,r9,video,out = map(Path,sys.argv[1:])
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    out.mkdir(exist_ok=True)
    args = load_pair(r2,r9)
    test(*args,video,out)
    stress(*args,out)
    verify_margin(*args,out)
    print('Synthetic inventory, names, HP and visibility. Host only. No return or hardware tests.')
