"""Stock mask registration and native R8 number geometry. No disc or capture exports."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from struct import unpack_from
import sys

import numpy as np

from ps1_vertical import BASE, CARDS, LABELS, NUMBERS, Values, fields, packet, descriptor, Frame, source
from test_ps1_native_ink import extent, pair_gap, table, read, VIDEO, sha256, pinned

# Actor, origin, descriptor family, visible row values. Family 47 and 52
# share the same nine descriptors. A frame cannot identify the caller.
EXTRA = [
    (37.5,'Serge',42,42,52,[50,50,9,85,7,5,8,7]),
    (160.0,'Pip',42,42,52,[458,458,36,85,20,35,20,16]),
    (172.0,'Serge',250,42,7,[547,547,53,85,31,50,11,28]),
    (172.0,'Norris',266,126,7,[339,452,42,85,24,39,8,21]),
    (172.0,'Pip',282,210,7,[458,458,36,85,20,35,20,16]),
    (175.5,'Kid',266,126,7,[486,486,45,90,28,39,13,22]),
]
MODE = {7:0,47:3,52:1}


def labels(t,n):
    k = unpack_from('<H',t,10+n*2)[0]
    out = {}
    for i in range(unpack_from('<I',t,k)[0]):
        d = unpack_from('<hhHHBBH',t,k+4+i*12)
        if d[2] in LABELS and LABELS[d[2]]!='Recovery':
            out[LABELS[d[2]]] = d
    assert len(out)==(3 if n==110 else 9)
    return out


class Card:
    def __init__(self,data):
        (main,_,_,self.code),gfx,_,self.ink = data
        self.t = gfx[0x3090:]
        self.frame = {n:Frame(main,b'',MODE[n],0,0,0) for n in MODE}
        self.fmt = Values(self.code,b'',0,0,0,0)
        self.calls = fields(self.code,0,26,243,243)
        for mode in (1,2,16):
            assert self.calls==fields(self.code,mode,26,243,243)
        self.labels = {n:labels(self.t,n) for n in MODE}
        assert self.labels[47]==self.labels[52]

    @lru_cache(None)
    def art(self,n,d,x,y):
        cmd, = packet(d,x,y,True)
        frame = self.frame[n]
        output = frame.draw([cmd])
        assert len(output)==2 and output==frame.draw(packet(d,x,y,False))[-2:]
        a,b,base = self.ink.art(output[0])
        u,v,top = self.ink.art(output[1])
        assert (u,v)==(a,b) and len(base)-len(top) in (0,1)
        base[:len(top)] = np.where(top,top,base[:len(top)])
        return self.ink.art(cmd),(a,b,base)

    def number(self,n,i,value,ax=250,ay=42):
        x,y,(ptr,_),pc,flags,color = self.calls[i]
        fmt = self.code[ptr-BASE:ptr-BASE+4]
        assert fmt==(b'%3d\0' if i<2 else b'%2d\0')
        text = fmt[:3].decode()%value
        digits = self.fmt.collect((x,y,(ptr,text),pc,flags,color))
        assert [j for _,_,j in digits]==[int(s)+(9 if i<2 else 21) for s in str(value)]
        assert digits[-1][:2]==(x+(24 if i<2 else 8),y)
        return [self.art(n,descriptor(self.t,j),xx+ax-250,yy+ay-42) for xx,yy,j in digits]


def merge(cells):
    left = min(x for x,_,_ in cells)
    right = max(x+m.shape[1] for x,_,m in cells)
    y = cells[0][1]
    out = np.zeros((len(cells[0][2]),right-left))
    for x,t,m in cells:
        assert t==y and len(m)==len(out)
        out[:,x-left:x-left+m.shape[1]] = m
    return left,y,out


def fit(cell,image,level):
    x,y,mask = cell
    ink = mask>=level
    def score(i,j):
        sample = image[y+j:y+j+len(mask),x+i:x+i+mask.shape[1]]>=level
        return 2*int((ink&sample).sum())/(int(sample.sum())+int(ink.sum()))
    best,_,dx,dy = max((score(i,j),-abs(i)-abs(j),i,j) for i in range(-3,4) for j in range(-2,3))
    return dx,dy,round(best,4),round(score(0,0),4)


def register(card,video):
    xx = ((np.arange(512)+.5)*640/512).astype(int)
    yy = ((np.arange(432)+.5)*480/432).astype(int)
    rows = []
    images = {}
    for key,actor,x,y,n,values in CARDS+EXTRA:
        if key not in images:
            if isinstance(key,str):
                images[key] = source(key)[4:,1:].mean(axis=2)
            else:
                images[key] = read(key,video)[np.ix_(yy,xx)].mean(axis=2)
        parts = {name:[card.art(n,d,x,y)] for name,d in card.labels[n].items()}
        parts.update({name+' value':card.number(n,i,v,x,y)
                      for i,(name,v) in enumerate(zip(NUMBERS,values))})
        for name,cells in parts.items():
            stock,live = [merge(group) for group in zip(*cells)]
            dx,dy,dice,zero = fit(stock,images[key],112)
            a,b,r,z = extent([live],112)
            sx,sy,sr,sz = extent([stock],112)
            value = values[NUMBERS.index(name.split()[0])] if name.endswith(' value') else ''
            rows.append([key,actor,name,value,stock[0]+dx,stock[1]+dy,dice,zero,
                         live[0],live[1],live[0]-stock[0]-dx,live[1]*2-stock[1]-dy,
                         a,b,r,z,a-sx-dx,2*b-sy-dy,r-sr-dx,2*z-sz-dy,a*1.25,b+8,r*1.25,z+8])
    return rows


def sweep(card,out):
    # The final digit of AGL and the leading digit of M.RES determine
    # both gaps. Count all 100 x 100 combinations, including zero.
    stats = []
    ns = {i:[card.number(7,i,v) for v in range(100)] for i in range(2,8)}
    for path in (0,1):
        for cut in (1,88,112,136):
            for offset in range(110,117):
                d = (offset,*card.labels[7]['M.RES'][1:])
                lab = card.art(7,d,250,42)[path]
                left = [pair_gap(v[-1][path],lab,cut) for v in ns[6]]
                right = [pair_gap(lab,v[0][path],cut) for v in ns[7]]
                gaps = np.minimum.outer(left,right)
                stats.append(['native' if path==0 else '240p',cut,offset,min(left),min(right),
                              int((gaps<0).sum()),int((gaps==0).sum()),int((gaps>0).sum())])
                if offset==113:
                    assert gaps.min()>=(1 if cut>=112 else 0)
                if path and cut in (1,112) and offset in (112,113,114):
                    print('M.RES',stats[-1])
    table(out/'ps1-r9-positions.csv','model threshold x left_min right_min overlap touch clear',stats)
    # Verify that all three lists emit exactly the candidate masks at a shared origin.
    for n in (47,52):
        for name in card.labels[7]:
            a,b = [card.art(i,card.labels[i][name],250,42)[1] for i in (7,n)]
            assert a[:2]==b[:2] and np.array_equal(a[2],b[2])
    rows = []
    for i,vals in ns.items():
        label = card.art(7,card.labels[7][NUMBERS[i]],250,42)[1]
        for cut in (1,112):
            gap = [pair_gap(label,v[0][1],cut) for v in vals]
            digit = [pair_gap(v[0][1],v[1][1],cut) for v in vals if len(v)==2]
            native = [pair_gap(v[0][0],v[1][0],cut) for v in vals if len(v)==2]
            ends = [extent([v[-1][1]],cut)[2]-250 for v in vals]
            assert min(gap)>=0 and min(digit)>=0
            rows.append([NUMBERS[i],cut,min(gap),min(digit),native.count(0),digit.count(0),min(ends),max(ends)])
    table(out/'ps1-r9-values.csv','field threshold label_gap digit_gap native_digit_touches digit_touches ink_end_min ink_end_max',rows)


def hp(card,out):
    assert labels(card.t,110)=={s:card.labels[7][s] for s in ('HP','slash','INNATE')}
    current = [card.number(7,0,i) for i in range(1000)]
    maximum = [card.number(7,1,i) for i in range(1,1000)]
    rows = []
    for path in (0,1):
        hp,slash,innate = [card.art(7,card.labels[7][s],250,42)[path]
                           for s in ('HP','slash','INNATE')]
        for cut in (1,112):
            start = [pair_gap(hp,v[0][path],cut) for v in current]
            left = [pair_gap(v[-1][path],slash,cut) for v in current]
            right = [pair_gap(slash,v[0][path],cut) for v in maximum]
            end = [pair_gap(v[-1][path],innate,cut) for v in maximum]
            assert min(start+left+right+end)>0
            for size in (1,2,3):
                lo,hi = 10**(size-1),10**size
                delta = np.subtract.outer(left[:hi],right[lo-1:hi-1])
                valid = np.arange(hi)[:,None]<=np.arange(lo,hi)
                diff = delta[valid]
                for dx in (-1,0,1):
                    gain = np.abs(diff)-np.abs(diff+2*dx)
                    rows.append(['native' if not path else '240p',cut,size,dx,len(diff),min(start[:hi]),
                                 min(left[:hi])+dx,min(right[lo-1:hi-1])-dx,min(end[lo-1:hi-1]),
                                 int((gain>0).sum()),int((gain<0).sum()),int((gain==0).sum())])
                    if dx and size==3:
                        assert gain.min()<0
    table(out/'ps1-r9-hp.csv','model threshold max_digits slash_dx pairs hp_gap left right innate_gap better worse same',rows)
    print('HP valid pairs per cutoff and model',sum(row[4] for row in rows[:9:3]))
    print('HP 240p bright minima and balance counts',rows[-3:])


def chart(cards,video,out):
    import json
    charts = []
    for index,top,height in ((2,60,16),(3,60,16),(1,60,16),(3,26,18)):
        key,actor,x,y,n,values = EXTRA[index]
        xx = ((np.arange(512)+.5)*640/512).astype(int)
        yy = ((np.arange(432)+.5)*480/432).astype(int)
        ref = read(key,video)[np.ix_(yy,xx)].mean(axis=2)
        start,width = (60,111) if top==60 else (4,159)
        row = [ref[y+top:y+top+height,x+start:x+start+width].astype(int).tolist()]
        for card in cards:
            grid = np.zeros((height//2,width))
            names,indices = (('AGL','M.RES'),(6,7)) if top==60 else (('HP','slash','INNATE'),(0,1))
            parts = [card.art(n,card.labels[n][s],x,y)[1] for s in names]
            for i in indices:
                parts.extend(pair[1] for pair in card.number(n,i,values[i],x,y))
            for u,v,mask in parts:
                dx,dy = u-x-start,v-(y+top)//2
                assert dx>=0 and dy>=0
                region = grid[dy:dy+len(mask),dx:dx+mask.shape[1]]
                assert region.shape==mask.shape
                region[mask>0] = mask[mask>0]
            row.append(grid.astype(int).tolist())
        charts.append(row)
    (out/'party-private.json').write_text(json.dumps(charts))


if __name__=='__main__':
    from test_ps1_party_disc import DIGEST, STEM, graphics, modules
    from ps1_party import restore
    from ps1_native_ink import texture
    r4,r8,r9,video,out = map(Path,sys.argv[1:])
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    out.mkdir(exist_ok=True)
    data = pinned(r4,r8)
    for disc in (1,2):
        patch = (r9/STEM.format(9,disc)).read_bytes()
        assert sha256(patch).hexdigest()==DIGEST[disc]
        assert modules(patch)==data[0] and texture(patch)[2]==data[3].archive
        gfx = graphics(patch)
        assert gfx==restore(data[1])
        print('R9 disc',disc,'code, native archive and revised graphics verified')
    before,after = Card(data),Card((data[0],gfx,data[2],data[3]))
    old,new = [register(c,video) for c in (before,after)]
    assert len(old)==len(new)==170
    for a,b in zip(old,new):
        assert a[:7]==b[:7] and b[6]>.85
        assert a[11]==b[11]==-1 and b[10]==(-1 if b[2]=='M.RES' else 0)
        assert a==b or b[2]=='M.RES'
        assert 0<=b[12]<b[14]<=512 and 0<=b[13]<b[15]<=224
    print('Stock horizontal anchor differences R8 and R9',Counter(a[10] for a in old),
          Counter(b[10] for b in new),'minimum Dice',min(b[6] for b in new))
    table(out/'ps1-r9-party.csv',
          'stock actor item value ref_x ref_y best_dice r8_dice r8_x r9_dice r9_x r9_y dx dy '
          'ink_x ink_y ink_r ink_b delta_left delta_top delta_right delta_bottom x640 y240 r640 b240',
          [a[:9]+b[7:] for a,b in zip(old,new)])
    sweep(after,out)
    hp(after,out)
    chart((before,after),video,out)
    print('Only host execution and projected ink. No emulator, live RAM or hardware checks.')
