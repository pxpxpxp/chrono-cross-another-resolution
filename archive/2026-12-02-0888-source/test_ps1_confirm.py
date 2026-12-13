"""R8 card dialog routing, spacing and registered letter checks. Host only."""
from collections import defaultdict
from pathlib import Path
from string import ascii_letters
import sys
import numpy as np

from test_ps1_card import (Card, Frame, rows, packet, pieces, bounds, union, area, load,
                           sha256, STEM, DIGEST, graphics, modules, restore,
                           VIDEO, read, CHARS, descriptor, table)
from ps1_alignment import coverage
from ps1_reference_cells import trace


class Dialog(Card):
    # Stop after both progress messages, before starting the actual operation.
    stops = (0x801ee14c, 0x801ecf20, 0x801ed970, 0x801edea0)
    # Sound, state notification, spinner, block list, navigation,
    # file name lookup, formatting and separate indexed text.
    skip = (0x801d9220, 0x801eaabc, 0x801eb530, 0x801eb36c, 0x801ec158,
            0x80010bb4, 0x80029684, 0x801d6490, 0x801eb1b8)

    def start(self, r, mem):
        pc = super().start(r, mem)
        mem.update({0x801f4130:self.choice, 0x801f3c68:0, 0x801f3c78:0,
                    0x801f4688:0, 0x801f3cbc:0, 0x801f3cc0:0, 0x801f44e4:0x800a0000, 0x801f44b0:0,
                    0x801f46c8+4*self.controller:self.occupied,
                    0x801f4b98+4*self.controller:0, 0x801f3c8c:1,
                    0x8007e9ec:self.move << 16, 0x8007e9e8:self.press << 16})
        # Synthetic save. 26 bytes of fields precede the two special flags.
        mem.update(dict.fromkeys(range(0x800a0024, 0x800a0048, 4), 0))
        mem[0x800a0040] = self.extra << 16
        self.notify = []
        self.bypass = False
        return pc

    def instruction(self, pc):
        if pc in (0x801eb7c0, 0x801eb7c4) and not self.extra:
            return 0x03e00008 if pc == 0x801eb7c0 else 0
        for stub in self.skip:
            if pc in (stub, stub+4):
                return 0x03e00008 if pc == stub else 0
        return super().instruction(pc)

    def observe(self, pc, r, mem):
        super().observe(pc, r, mem)
        if pc == 0x800dc930 and r[31] in (0x801ecb10,0x801ed50c):
            r[2] = 0   # visible block prompt
        if pc == 0x801eb934:
            self.bypass = r[3] == 2
        if self.extra:
            assert pc != 0x801eb93c
        if pc == 0x801eb924:
            assert r[2] == self.extra
        if pc == 0x801eb1b8:
            r[2] = self.valid
        if pc == 0x80010bb4:
            r[2] = 0
        if pc == 0x801eaabc:
            self.notify.append(r[4])
        if pc in self.stops:
            self.end = mem[0x801f4110], mem[0x801f4130]


def dialog(code, gfx, state, slot=0, choice=0, move=0, press=0, occupied=1, valid=0, extra=0):
    q = Dialog(code, b'', 6, 0, 0, 0)
    q.setup(gfx)
    q.choice, q.move, q.press = choice, move, press
    q.occupied, q.valid, q.extra = occupied, valid, extra
    return q.go(layout=int(state in (32,33)), flags=state, controller=slot, width=2)


def cases(slot):
    for state, base in [(2,41), (17,47), (33,51), (49,55), (50,55)]:
        yield state, {}, [base+slot,43]
    for state, empty in [(16,46), (32,50)]:
        yield state, {}, [44,45]
        yield state, dict(occupied=0), [44,empty]
        yield state, dict(valid=1), [44]
    for flags in (1,2,3):
        yield 32, dict(valid=1, extra=flags), [44,133 if flags&1 else 132]
    for state, base in [(18,49), (48,53+slot)]:
        for choice in (0,1):
            yield state, dict(choice=choice), [base]
    for i,state in enumerate((64,65,66,67,80,96,112)):
        yield state, {}, [57+2*i+slot]


def controls(code, gfx, frame):
    count = 0
    for state in (18,48):
        for slot in (0,1):
            for choice in (0,1):
                for move, press in [(0,0),(0x1000,0),(0x4000,0),(0,32)]:
                    q = dialog(code, gfx, state, slot, choice, move, press)
                    selected = choice ^ bool(move)
                    dest = ((17,16) if state == 18 else (49,1))[choice] if press else state
                    assert q.end == (dest,selected)
                    assert q.notify == ([dest] if press else [])
                    assert q.pointers == [(408,352+22*selected,1)]
                    tri, = frame.draw(q.arrows)
                    y = 176+11*selected
                    assert tri[1:] == (408 | y<<16, 408 | (y+6)<<16, 431 | (y+3)<<16)
                    assert bounds(rows(q)[1+selected][0])[:2] == (432,2*y)
                    count += 1
    return count


def geometry(q, frame):
    output = frame.draw(q.commands)
    assert len(output) == 2*len(q.commands)
    cells = [union([bounds(a),bounds(b)]) for a,b in zip(output[::2],output[1::2])]
    assert all(0<=x<r<=640 and 0<=y<z<=224 for x,y,r,z in cells)
    assert not any(area(c,d) for i,c in enumerate(cells) for d in cells[:i])
    for quad in (True,False):
        art = [cmd for x,y,_,n in q.gcalls for _,piece in pieces(q.gfx,n)
               for cmd in packet(piece,x,y,quad)]
        border = frame.draw(art)
        assert all(len(v) == 9 for v in border if len(v)>1)
        rects = [bounds(v) for v in border if len(v)==9]
        assert not any(area(c,d) for c in cells for d in rects)
        arrows = frame.draw(q.arrows) if q.arrows else []
        assert frame.draw(art+q.arrows+q.commands) == border+arrows+output
        if arrows:
            t = arrows[0]
            arrow = (408,t[1]>>16,431,t[2]>>16)
            assert not any(area(arrow,d) for d in rects+cells)
    return cells,rects


def lines(q, cells):
    # Keep descenders and periods attached to their own pen line.
    for k, group in enumerate(rows(q)):
        start = q.rows[k][4]
        label = q.messages[k] if k<len(q.messages) else ('YES','NO')[k-1]
        by_line = defaultdict(list)
        for i,cmd in enumerate(group):
            line = (bounds(cmd)[1]-q.rows[k][2])//18
            by_line[line].append((cmd,cells[start+i]))
        for line,items in by_line.items():
            yield label,line,items


def span(mask, x, y):
    yy,xx = np.where(mask>=112)
    assert len(xx)
    return (x+int(xx.min()), y+int(yy.min()), x+int(xx.max())+1, y+int(yy.max())+1)


def measure(frame, source, ref, new, ids, samples):
    from ps1_tracking_pixels import pair_gap
    masks = []
    pairs = []
    for (p,_),(q,(x,y,r,z)) in zip(ref,new):
        assert p == q
        a,b,d,e = bounds(p)
        cell = source[b:e,a:d]
        ink = coverage(np.where(cell>=88,cell,0),trace(frame,q))
        assert ink.shape == (z-y,r-x)
        ch = ids.get(p[2]&65535)
        if ch:
            assert cell.max()>=112 and ink.max()>=112
            samples[ch].append((cell,ink))
        if masks and x == masks[-1][0]+masks[-1][2].shape[1]+1:
            gap = pair_gap(masks[-1], (x,y,ink), 88)
            if gap is not None:
                pairs.append(gap)
        masks.append((x,y,ink))
    a,b,d,e = union([bounds(p) for p,_ in ref])
    x,y,r,z = union([box for _,box in new])
    grid = np.zeros((z-y,r-x))
    for u,v,mask in masks:
        grid[v-y:v-y+len(mask),u-x:u-x+mask.shape[1]] = mask
    return (*span(source[b:e,a:d],a,b),*span(grid,x,y),len(pairs),min(pairs,default=''))


def inspect(stock, code, gfx, frame, video, out):
    shots = {}
    seen_shots = set()
    samples = defaultdict(list)
    ids = {descriptor(gfx[0x8d3c:],CHARS[ch])[2]:ch for ch in ascii_letters}
    ledger, ink = {}, []
    records = set()
    count = 0
    for slot in (0,1):
        for state, kw, expected in cases(slot):
            a,b = [dialog(v,gfx,state,slot,**kw) for v in (stock, code)]
            assert a.messages == b.messages == expected
            assert a.gcalls == b.gcalls and a.arrows == b.arrows
            assert a.rows == b.rows and len(a.commands) == len(b.commands)
            assert all(p[::2]==q[::2] and p[1]>>16==q[1]>>16 for p,q in zip(a.commands,b.commands))
            if kw.get('extra'):
                assert b.bypass
            records.update(expected)
            cells, borders = geometry(b, frame)
            refs = list(lines(a,list(map(bounds,a.commands))))
            new = list(lines(b,cells))
            assert len(refs) == len(new)
            count += 1
            for (rec,j,ref),(label,i,row) in zip(refs,new):
                assert (rec,j,len(ref)) == (label,i,len(row))
                key = state,slot,rec,j
                old = union([v for _,v in ref])
                x,y,r,z = union([v for _,v in row])
                assert x==old[0] and y==old[1]//2
                assert r-old[2] == {132:7,133:2}.get(rec,0)
                gaps = [v[0]-u[2] for (_,u),(_,v) in zip(row,row[1:])]
                assert min(gaps)>=1
                right = min(a-r for a,b0,d,e in borders if a>=r and b0<z and e>y)
                values = (*key,len(row),*old,x,y,r,z,y+8,z+8,min(gaps),right)
                prior = ledger.setdefault(key,values)
                assert prior == values
                if (slot and state not in (2,64)) or key in seen_shots:
                    continue
                t = None
                if state in (16,32) and rec==44 and kw==dict(valid=1):
                    t = 84.8 if state==16 else 93.
                elif state==18 and kw['choice']==1:
                    t = 87.
                elif state==33:
                    t = 94.75
                elif slot and state in (2,64):
                    t = 99.0 if state == 2 else 99.5
                if t:
                    if t not in shots:
                        rgb = read(t,video).astype(float)
                        yy = ((np.arange(432)+.5)*480/432).astype(int)
                        shots[t] = rgb[yy]
                    ink.append((*key,t,*measure(frame,shots[t].mean(axis=2),ref,row,ids,samples)))
                    seen_shots.add(key)
    assert records == set(range(41,71)) | {132,133}
    assert len(ink)==19 and min(v[-1] for v in ink)>=1
    assert all(v[6]==2*v[10] for v in ink)
    assert [(v[:4],v[11]-v[7]) for v in ink if v[7]!=v[11]] == [((64,1,58,1),-1)]
    assert [(v[0],v[2],v[3],v[9]-v[5]) for v in ink if v[5]!=v[9]] == [
        (16,44,0,1),(32,44,0,1),(18,49,0,1)]
    for cell,ink_m in samples['M']:
        for stripe in (cell[13],ink_m[6]):
            lit = stripe>=112
            assert np.count_nonzero(lit & ~np.r_[False,lit[:-1]]) == 3
    table(out/'card_letters.csv','letter samples',[(ch,len(samples[ch])) for ch in sorted(ascii_letters)])
    red = shots[87.][374:387,405:432]
    yy,xx = np.where((red[:,:,0]-red[:,:,1]>60) & (red[:,:,0]>100))
    print('Stock NO triangle red bounds',405+xx.min(),374+yy.min(),406+xx.max(),375+yy.max())
    print(count,'host fixtures,',len(records),'message IDs,',len(ledger),'line entries across states and slots.')
    print(len(ink),'registered lines,',sum(v[-2] for v in ink),'projected pairs, min gap',min(v[-1] for v in ink))
    print('Letter samples',sum(map(len,samples.values())),'M',len(samples['M']))
    table(out/'dialogs.csv','state slot record line cells ref_x ref_y ref_end ref_bottom x y end bottom '
          'y240 bottom240 min_cell_gap right_frame_gap', ledger.values())
    table(out/'measured.csv','state slot record line seconds ink_x ink_y ink_end ink_bottom '
          'proj_x proj_y proj_end proj_bottom pairs min_ink_gap',ink)
    return samples


def check(r2,r6,r7,r8,video,out):
    if not __debug__:
        raise RuntimeError("Run without -O")
    assert sha256(video.read_bytes()).hexdigest() == VIDEO
    out.mkdir(exist_ok=True)
    stock, parts, _, old = load(r2,r6,r7)
    gfx = restore(old)
    for d in (1,2):
        patch = (r8/STEM.format(8,d)).read_bytes()
        assert sha256(patch).hexdigest()==DIGEST[d]
        assert modules(patch)==parts and graphics(patch)==gfx
    main,_,_,code = parts
    frame = Frame(main,b'',6,0,0,0)
    print(controls(code,gfx,frame),'modeled choice transitions')
    inspect(stock,code,gfx,frame,video,out)
    print('Host only. No physical media, write, load, exit or timing tests.')


if __name__ == '__main__':
    check(*map(Path,sys.argv[1:]))
