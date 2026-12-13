"""US banner, Customize and Elements comparisons. Host fixtures only."""
from itertools import product
from pathlib import Path
from string import ascii_letters
import sys
import json
import numpy as np

from cached_text import CHARS
from native_items import QUADS, descriptor, graphics
from ps1_card import STEM, sha256, restore
from ps1_r7_compare import table
from ps1_trials import read, VIDEO
from test_origins import modules
from test_ps1_card_disc import DIGEST
from test_ps1_controller import load
from test_ps1_controller import Controls, rows, Frame, box, area, union, pieces, packet



class Card(Controls):
    stops = (0x801ee14c,)

    def start(self, r, mem):
        super().start(r, mem)
        mem.update({0x801f4108:self.layout, 0x801f4110:self.flags,
                    0x801f414c:0, 0x8007e9e8:0, 0x8007e9ec:0,
                    0x801f3cb0:self.controller, 0x801f31a4:self.width, 0x801f31cc:0x100a0})
        self.pointers = []
        self.arrows = []
        return 0x801ec2d0

    def instruction(self, pc):
        for stub in [0x800dc930]:
            if pc in (stub, stub+4):
                return 0x03e00008 if pc == stub else 0
        return super().instruction(pc)

    def observe(self, pc, r, mem):
        if pc == 0x800dc930:
            r[2] = 1
        if pc == 0x801d6974:
            self.pointers.append(tuple(r[4:7]))
        if pc == 0x800113a4:
            ptr = r[5]
            assert ptr == QUADS+40*len(self.commands)+20*len(self.arrows)
            size = mem[ptr] >> 24
            assert size in (4, 9)
            cmd = tuple(mem[ptr+4*i] for i in range(1, size+1))
            (self.arrows if size == 4 else self.commands).append(cmd)
            return
        super().observe(pc, r, mem)


def card(code, gfx, load=0, menu=1, slot=0, hidden=0):
    q = Card(code, b'', 6, 0, 0, 0)
    q.setup(gfx)
    return q.go(layout=load, flags=menu, controller=slot, width=hidden)


class Window(Controls):
    """Run from the Customize window selector. Neutral color and no transparency shim."""
    stops = (0x801ea330,)

    def start(self, r, mem):
        super().start(r, mem)
        mem.update({0x801f36f0:self.flags, 0x8007e7a4:self.layout, 0x801f36f8:0,
                    0x801f36fc:0, 0x801f3c54:self.width, 0x801f3c58:0})
        self.widths = []
        self.ptr = QUADS
        self.art = []
        self.text = True
        return 0x801ea310

    def instruction(self, pc):
        # Frame color lookup and semi-transparency setter. Coordinates only.
        for addr in (0x8001b7d4, 0x80011474):
            if pc in (addr, addr+4):
                return 0x03e00008 if pc == addr else 0
        return super().instruction(pc)

    def observe(self, pc, r, mem):
        if pc == 0x801e8a8c:
            self.text = False
        if pc == 0x800113a4:
            ptr = r[5]
            assert ptr == self.ptr
            self.ptr += 4+4*(mem[ptr] >> 24)
            if not self.text:
                self.art.append(tuple(mem[j] for j in range(ptr+4, self.ptr, 4)))
                return
        super().observe(pc, r, mem)
        if pc in (0x801e89f0, 0x801e8a4c):
            self.widths.append(r[2])


def win(code, gfx, k, moving=0, phase=0):
    call = Window(code, b'', 5, 0, 0, 0)
    call.setup(gfx)
    return call.go(k, flags=moving, width=phase)


class Elements(Controls):
    stops = (0x801e2978,)

    def start(self, r, mem):
        super().start(r, mem)
        # Set injected panel position and settled menu state. The first
        # three instructions below derive the text inset from the globals.
        mem.update({0x801f32fc:253, 0x801f3300:336, 0x801f3308:self.layout,
                    0x801f4110:0, 0x801f414c:26, 0x801f4158:0, 0x801f4120:15,
                    0x801f4128:self.flags, 0x801f4130:0, 0x801f3318:0, 0x801f3304:0})
        return 0x801e2364

    def instruction(self, pc):
        if pc in (0x801dfbdc, 0x801dfbe0):
            return 0x03e00008 if pc == 0x801dfbdc else 0
        return super().instruction(pc)

    def observe(self, pc, r, mem):
        if pc == 0x801dfbdc:
            r[2] = 0
        super().observe(pc, r, mem)


def elements(code, gfx, state, idx):
    q = Elements(code, b'', 2, 0, 0, 0)
    q.setup(gfx)
    return q.go(layout=state, flags=idx)


def bounds(cmd):
    return cmd[1] & 65535, cmd[1] >> 16, cmd[7] & 65535, cmd[7] >> 16


def check_card(main, code, g, new):
    frame = Frame(main, b'', 6, 0, 0, 0)
    peak = 0
    cases = 0
    for is_load, menu, slot, hidden in product(range(2), repeat=4):
        a, b = [card(code, gfx, is_load, menu, slot, hidden) for gfx in (g, new)]
        assert a.arrows == b.arrows and a.messages == b.messages and a.gcalls == b.gcalls
        assert a.pointers == b.pointers == ([(202, 350+18*slot, 1)] if menu else [])
        assert [r[:4] for r in a.rows] == [r[:4] for r in b.rows]
        if menu:
            assert rows(a)[-1] == rows(b)[-1]
            (tri,) = frame.draw(b.arrows)
            assert tri[1:] == (202 | (175+9*slot)<<16, 202 | (181+9*slot)<<16, 225 | (178+9*slot)<<16)
        if menu and hidden:
            assert b.messages == [40] and a.commands == b.commands
        else:
            assert b.messages[0] == 38+is_load
            assert len(b.commands) == len(a.commands)+4
            assert union([box(v) for v in frame.draw(rows(b)[0])]) == (96,139,367+20*is_load,147)
        text = frame.draw(b.commands)
        assert len(text) == 2*len(b.commands)
        cells = [union([box(u), box(v)]) for u,v in zip(text[::2],text[1::2])]
        assert not any(area(u,v) for i,u in enumerate(cells) for v in cells[:i])
        for quad in (False, True):
            art = []
            for x,y,_,n in b.gcalls:
                for _,rec in pieces(new, n):
                    art.extend(packet(rec, x, y, quad))
            borders = frame.draw(art)
            assert not any(area(box(u),v) for u in borders if len(u)==9 for v in cells)
            out = frame.draw(art+b.arrows+b.commands)
            assert out == borders+(frame.draw(b.arrows) if b.arrows else [])+text
            peak = max(peak, 4+sum((1+len(v))*4 for v in out))
        cases += 1
    print(cases, 'card states, 2 border forms. No overlaps. Selector unchanged. Peak modeled bytes', peak)


def check_windows(main, code, stock, gfx):
    fr = Frame(main, b'', 5, 0, 0, 0)
    contacts = set()
    for k,phase in product(range(15), range(4)):
        a = win(code, gfx, k, phase=phase)
        assert a.messages == [91,91,92+k,92+k]
        assert len(a.art) == 30
        if phase == 0:
            assert not win(code, gfx, k, moving=1).commands
            old = win(stock, gfx, k)
            assert a.art == old.art
            for j, (prev, row) in enumerate(zip(rows(old), rows(a))):
                assert len(prev) == len(row)
                assert all(u[::2] == v[::2] and (u[1]>>16) == (v[1]>>16) for u,v in zip(prev,row))
                assert a.rows[j][1] == 184+(176-a.widths[j])//2
                assert abs(a.rows[j][1]-old.rows[j][1]) <= 1
        art = fr.draw(a.art)
        assert bounds(art[0]) == (330,185,362,201)
        assert sum(bounds(q)[3] > 224 for q in art[:17]) == 2
        text = fr.draw(a.commands)
        assert fr.draw(a.commands+a.art) == text+art
        # Exclude intentional background fill. Corner rectangles extend below
        # the active aperture. Keep the raw coordinates for comparison.
        for i,cmd in enumerate(art[:17]):
            for letter in text:
                if area(bounds(cmd), box(letter)):
                    contacts.add((k, i, box(letter), bounds(cmd)))
    assert contacts == {(8, 3, (212,177,222,186), (138,185,218,225))}
    print('15 names x 4 decorative phases. No decoration contact. One corner box touches Q:', contacts)
    print('Two corner bounds end at exclusive 225. Original 450. Texture and clipping unknown.')


def record(data, video, out):
    from collections import Counter, defaultdict
    from test_ps1_controller import controller
    from ps1_reference_cells import trace
    from ps1_alignment import coverage
    from ps1_tracking_pixels import pair_gap

    stock, (main, _, _, code), _, g = data
    gfx = restore(g)
    ids = {descriptor(gfx[0x8d3c:], CHARS[ch])[2]:ch for ch in ascii_letters}
    ledger, fields, contacts = [], [], []
    atlas = defaultdict(list)
    seen = Counter()
    boards = {}
    gaps = []
    shapes = []
    previous = set('EGJUXYZjqx')
    pictures = {}

    def photo(time, width):
        if time not in pictures:
            rgb = read(time, video)
            gray = rgb.mean(axis=2)
            xx = ((np.arange(width)+.5)*640/width).astype(int)
            yy = ((np.arange(432)+.5)*480/432).astype(int)
            pictures[time] = gray[np.ix_(yy, xx)]
        return pictures[time]

    def add(group, idx, line, mode, ref, new, time=None, prior=None):
        frame = Frame(main, b'', mode, 0, 0, 0)
        width = 640 if mode == 6 else 512
        assert len(ref) == len(new) > 0
        old = union([bounds(x) for x in ref])
        pts = frame.draw(new)
        assert len(pts) == 2*len(new)
        loc = union([box(x) for x in pts])
        assert loc[1] == old[1]//2
        assert all(u[::2] == v[::2] and u[1]>>16 == v[1]>>16 for u,v in zip(ref,new))
        assert all(1 <= (q[1]&65535)-(p[3]&65535) for p,q in zip(new,new[1:]))
        origin = round(loc[0]*640/width)
        end = round(loc[2]*640/width)
        r7 = union([box(x) for x in frame.draw(prior)]) if prior else loc
        ledger.append((group,idx,line,time or '',len(new),*old,*r7,*loc,origin,end,loc[1]+8,loc[3]+8))
        if time is None:
            return
        source = photo(time,width)
        cropped = source[old[1]:old[3],old[0]:old[2]]
        yy,xx = np.where(cropped>=112)
        assert len(xx)
        grid = np.zeros((loc[3]-loc[1],loc[2]-loc[0]))
        last = None
        for i,(p,q) in enumerate(zip(ref,new)):
            x,y,r,z = bounds(p)
            a,b,d,e = union([box(v) for v in pts[i*2:i*2+2]])
            ch = ids.get(q[2]&65535,'')
            cell = source[y:z,x:r]
            draws = trace(frame,q)
            ink = coverage(np.where(cell>=88,cell,0),draws)
            assert ink.shape == (e-b,d-a)
            grid[b-loc[1]:e-loc[1],a-loc[0]:d-loc[0]] = ink
            if ch:
                assert cell.max() >= 112 and ink.max() >= 88, (group,idx,ch)
                seen[ch] += 1
                if ch in 'MmEGUY':
                    # Count separate stems at the last strong odd-source row.
                    # The final even-only row on a 15-high M is half brightness.
                    for cut in (100,112,128):
                        def sections(arr):
                            lit = arr >= cut
                            return int(np.count_nonzero(lit & ~np.r_[False,lit[:-1]]))
                        n = 13
                        assert np.array_equal(ink[n//2]>=cut, cell[n]>=cut)
                        if ch in 'Mm' and cut == 112:
                            assert sections(ink[6]) == 3 and np.max(ink[7:]) < cut
                        shapes.append((group,idx,line,i,ch,cut,sections(cell[n]),sections(ink[n//2]),
                                       int(np.where(cell>=cut)[0].max()),int(np.where(ink>=cut)[0].max())))
                # Elements text lines can touch. Never use those as the independent samples.
                if group != 'Elements':
                    atlas[ch].append(cell)
                if last and last[0] == a-1:
                    gap = pair_gap(last[1],(a,b,ink),88)
                    if gap is not None:
                        gaps.append(gap)
                last = (d,(a,b,ink))
            else:
                last = None
        ys,xs = np.where(grid>=112)
        fields.append((group,idx,line,int(xx.min())+old[0],int(xx.max())+old[0]+1,
                       int(yy.min())+old[1],int(yy.max())+old[1]+1,int(xs.min())+loc[0],
                       int(xs.max())+loc[0]+1,int(ys.min())+loc[1],int(ys.max())+loc[1]+1))
        if group == 'Card' and line == 0 and idx != 40:
            assert abs(old[2]-int(xx.max())-old[0]-1) <= 1
            boards[str(idx)] = dict(stock=source[274:300,88:488].astype(int).tolist(),
                                    target=grid.astype(int).tolist(), x=loc[0]-88, y=loc[1]-137,
                                    old=r7[2], new=loc[2])

    for k, time in enumerate([81.,89.]):
        old = card(stock,gfx,k)
        now = card(code,gfx,k)
        initial = card(code,g,k)
        add('Card',38+k,0,6,rows(old)[0],rows(now)[0],time,rows(initial)[0])
        for i,y in enumerate([332,350,368]):
            def pick(q):
                return [cmd for cmd in rows(q)[1] if y<=cmd[1]>>16<y+18]
            add('Card',40,i,6,pick(old),pick(now),time)

    for k in range(15):
        old,now = [win(v,gfx,k) for v in (stock,code)]
        if k==0:
            add('Customize',91,0,5,rows(old)[0],rows(now)[0],71.5)
        add('Customize',92+k,1,5,rows(old)[1],rows(now)[1],71.5 if k==0 else None)

    for state,slot,num,lines,time in [(0,0,71,3,47.),(0,1,72,2,None),(1,0,134,3,51.),(4,0,77,4,53.)]:
        old,now = [elements(v,gfx,state,slot) for v in (stock,code)]
        assert old.messages == now.messages == [num]
        assert len(old.commands)==len(now.commands)
        fr = Frame(main,b'',2,0,0,0)
        assert fr.draw(now.commands) == Frame(main,b'',7,0,0,0).draw(now.commands)
        assert all(344<=cmd[1]>>16<344+lines*18 for cmd in now.commands)
        for i in range(lines):
            def line(q):
                return [cmd for cmd in q.commands if (cmd[1]//65536-344)//18 == i]
            add('Elements',num,i,2,line(old),line(now),time)
        rect = [union([box(p) for p in fr.draw([cmd])]) for cmd in now.commands]
        for i,q in enumerate(now.commands):
            for j in range(i):
                if area(rect[j],rect[i]):
                    contacts.append((num,now.commands[j],q,rect[j],rect[i]))

    table(out/'strokes.csv','menu record line cell letter cutoff original_stems projected_stems original_base projected_base',shapes)
    print('M/m at level 112 by letter, stems and final row',Counter((v[4],v[7],v[9]) for v in shapes if v[4] in 'Mm' and v[5]==112))
    print(len(ledger),'item comparisons,',len(fields),'with sampled 480i references.')
    print('New observed letters',sorted(previous.intersection(seen)),'remaining',sorted(previous-set(seen)))
    print(sum(seen.values()),'sampled letter instances. M/m',seen['M'],seen['m'])
    print(len(gaps),'same-word projected pairs with shared bright rows, minimum gap',min(gaps))
    assert min(gaps)>=1
    table(out/'items.csv','menu record line stock_seconds cells ref_left ref_top ref_end ref_bottom '
          'r7_left r7_top r7_end r7_bottom r8_left r8_top r8_end r8_bottom x640 end640 y240 bottom240',ledger)
    table(out/'ink.csv','menu record line ref_x ref_end ref_y ref_bottom projected_x projected_end '
          'projected_y projected_bottom',fields)
    table(out/'letters.csv','letter instances newly_registered',
          [(ch,seen[ch],int(ch in previous and seen[ch]>0)) for ch in sorted(ascii_letters)])
    assert all(item[3:5] == item[7:9] for item in fields if item[0] == 'Card')
    (out/'boards.json').write_text(json.dumps(boards))
    # Source shapes from isolated Field and Battle words. They sit on a 24-row
    # pitch, so neither the upper nor lower sample comes from a suspect pair.
    for page,time in enumerate([74.1,76.8]):
        img = photo(time,512)
        for p in controller(stock,gfx).go(page,controller=0).commands:
            ch = ids.get(p[2]&65535)
            if ch in ('p','y','m','u','s') and (p[0]&255)==128:
                x,y,r,z = bounds(p)
                atlas[ch].append(img[y:z,x:r])
    tests = []
    assert len(contacts)==3
    for num,p,q,upper,lower in contacts:
        first,second = [ids[v[2]&65535] for v in (p,q)]
        for cut in [64,88,112,136]:
            estimates = []
            for a,b in product(atlas[first],atlas[second]):
                # Both samples use neutral, full-bright text.
                masks = []
                for cmd,img in [(p,a),(q,b)]:
                    x,y,r,z = bounds(cmd)
                    assert img.shape == (z-y,r-x)
                    mask = coverage(np.where(img>=88,img,0),trace(fr,cmd))
                    masks.append(mask)
                # Count completely empty rows even if ink is offset in X.
                yy = [np.where(v>=cut)[0] for v in masks]
                estimates.append(int(lower[1]+yy[1].min()-upper[1]-yy[0].max()-1))
            tests.append([num,first,second,area(upper,lower),cut,len(estimates),min(estimates),max(estimates)])
            assert estimates and min(estimates) >= 1
    print('Cross-line modeled ink gaps across',sum(row[5] for row in tests),'threshold checks',
          min(row[6] for row in tests),'to',max(row[7] for row in tests),'rows')
    table(out/'tails.csv','record upper lower overlap_area threshold pairs min_rows max_rows',tests)


def check(r2,r6,r7,r8,video,out):
    assert sha256(video.read_bytes()).hexdigest() == VIDEO
    out.mkdir(exist_ok=True)
    data = load(r2,r6,r7)
    stock, parts, _, gfx = data
    main, _, _, code = parts
    new = restore(gfx)
    for d in (1,2):
        patch = (r8/STEM.format(8,d)).read_bytes()
        assert sha256(patch).hexdigest() == DIGEST[d]
        assert modules(patch) == parts and graphics(patch) == new
    check_card(main, code, gfx, new)
    check_windows(main, code, stock, new)
    record(data,video,out)
    print('Host and projected pixels only. No media access, input timing or return test.')


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
