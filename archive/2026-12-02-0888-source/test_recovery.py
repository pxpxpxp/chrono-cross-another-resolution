"""Execute Equipment number callers and project the resulting sprite lists."""
from pathlib import Path
from native_items import BASE, BUTTONS, Native, descriptor, graphics, linked, run
from test_origins import modules
from description_records import Transform


class Equipment(Native):
    stops = (0x801d769c, 0x801d795c, 0x801e6668)

    def start(self, r, m):
        r[29] = 0xc000
        self.regions = ((BASE, self.main),)
        m.update(dict.fromkeys(range(0xbf00, 0xc100, 4), 0))
        m.update({0x801f4000: BUTTONS, 0x801f40d4: 128, 0x800719ac: 0,
                  0x8006ebe4: self.value << 24, 0xc07c: self.layout, 0xc080: 20,
                  0xc020: 42, 0xc028: 42, 0x8007ee0c: 0})
        if not self.layout:
            r[30] = self.value
            return 0x801e6508
        r[22] = r[23] = 42
        return 0x801d7454

    def instruction(self, pc):
        if pc in (0x80029684, 0x80029688):
            return 0x03e00008 if pc == 0x80029684 else 0
        return super().instruction(pc)

    def observe(self, pc, r, m):
        if pc == 0x80029684:
            off = r[5]-BASE
            fmt = self.main[off:off+4]
            assert fmt == (b'%2d\0' if self.layout else b'%3d\0'), fmt
            m[r[4]] = int.from_bytes(fmt % r[6], 'little')
        if pc == 0x8004257c:
            self.calls.append((r[4], r[5], r[7]))

    def number(self, layout, value):
        self.calls, self.layout, self.value = [], layout, value
        run(b'', '', 0, 0, True, call=self)
        return self.calls


def packet(desc, x, y, quad, bits=0):
    dx, dy, uv, pal, w, h, page = desc
    xy = x+dx | ((y+dy) << 16)
    page = (page & 511) | bits
    if quad:
        return [(0x2c808080, xy, uv | (pal << 16), xy+w, uv+w | (page << 16),
                 xy+(h << 16), uv+(h << 8), xy+w+(h << 16), uv+w+(h << 8))]
    return [(0xe1000000 | page,), (0x64808080, xy, uv | (pal << 16), w | (h << 16))]


def project(data, gfx, digits, mode=3, quad=True, label=47):
    from struct import unpack_from
    main, font, head, _ = data
    p = Transform(main, head, mode, 0, 0, 0)
    table = gfx[0x3090:]
    offset, = unpack_from('<H', table, 10+2*label)
    desc = unpack_from('<hhHHBBH', table, offset+4)
    commands = packet(desc, 42, 42, quad) if label else []
    for x, y, n in digits:
        commands += packet(descriptor(table, n), x, y, quad, 0x60)
    # Companion packet activates the menu pass outside the measured band.
    commands += [(0xe1000008,)] + list(p.sprites(288, 340, 'Magic.'))
    p.prepare(font, commands)
    return {(x, y) for x, y in linked(p)[0] if y < 120}


def compare(old, new, gfx):
    assert old[2] == new[2]
    assert old[3][:0x22664] == new[3][:0x22664]
    assert old[3][0x2266c:] == new[3][0x2266c:]
    q = Equipment(new[3], new[2], 3, 0, 0, 0)
    cases = {}
    for layout in (2, 1, 16, 0):
        for value in range(100 if layout else 1000):
            calls = q.number(layout, value)
            if layout:
                assert calls[0] == (42, 42, 47 if layout == 2 else 52)
            digits = [(x, y, n) for x, y, n in calls if y == 121 and x >= 178]
            end = 200 if layout else 194
            assert digits == [(end-8*i, 121, 21+int(c))
                              for i, c in reversed(list(enumerate(str(value)[::-1])))]
            cases[layout, value] = digits
    print('1300 overlay caller traces passed at X=42 Y=42, with stubbed printf and GPU.')
    samples = []
    for quad in (True, False):
        for layout in (2, 0):
            label = 47 if layout else 0
            masks = {}
            for k, data in enumerate((old, new)):
                background = project(data, gfx, [], label=label, quad=quad)
                if k == 0:
                    original = background
                assert original == background
                if label:
                    assert background == project(data, gfx, [], label=52, quad=quad)
                rows = [v for (l, n), v in cases.items() if l == layout]
                for d in sorted({d for row in rows for d in row}):
                    masks[k, d] = project(data, gfx, [d], label=label, quad=quad)-background
                    assert masks[k, d]
                touching = overlap = 0
                for i, row in enumerate(rows):
                    parts = [masks[k, d] for d in row]
                    if k:
                        assert max(parts[-1])[0] == 207
                        if layout:
                            assert min(parts[0])[0]-max(background)[0] >= 8
                    touching += any(min(b)[0]-max(a)[0] < 2 for a,b in zip(parts, parts[1:]))
                    overlap += any(a & b for a,b in zip(parts, parts[1:]))
                    if layout or i in (0, 9, 10, 11, 12, 18, 21, 88, 99, 100, 888, 999):
                        ink = project(data, gfx, row, label=label, quad=quad)
                        assert ink == background.union(*parts)
                        if quad and layout and i in (9, 10, 11, 12, 88):
                            samples.append((k, i, ink))
                print('quad' if quad else 'sprite', 'Recovery' if layout else 'alternate stat',
                      127+k, len(rows), 'synthetic values, no blank column', touching,
                      'shared pixels in', overlap, 'values')
                if k:
                    assert touching == overlap == 0
    for y, mode in ((121, 2), (169, 3), (119, 3), (123, 3), (121, 3)):
        for x in (175, 176, 177, 178, 185, 186, 192, 193, 194, 199, 200, 201, 202):
            for n in (21, 22, 29):
                raw = x + descriptor(gfx[0x3090:], n)[0]
                if y == 121 and mode == 3 and 176 <= raw <= 201:
                    continue
                d = [(x, y, n)]
                assert project(old, gfx, d, mode) == project(new, gfx, d, mode)
    print('Mode 2, M.DEF., adjacent rows and outside edges unchanged in sampled controls.')
    return samples


def check(a, b):
    from hashlib import sha256
    prior = ('8a2a490793a4a0b27fda4b3963242fdd558a0b4b62ca8c9684cc33705e9738ad',
             'e3e7b06cb09aa62ea04e11c34605a1a16de002b0390cb161a6cb823ac9f3ff06')
    for disc in (1, 2):
        files = [next(p.glob(f'*Disc{disc}.bps')).read_bytes() for p in (a, b)]
        assert sha256(files[0]).hexdigest() == prior[disc-1]
        pair = [modules(f) for f in files]
        gfx = graphics(files[0])
        assert gfx == graphics(files[1])
        if disc == 1:
            first = pair, gfx
        else:
            assert first == (pair, gfx)
    print('Both discs have identical extracted modules and graphics. Testing shared data once.')
    return compare(*pair, gfx)


if __name__ == '__main__':
    import sys
    samples = check(*map(Path, sys.argv[1:3]))
    if len(sys.argv) == 4:
        from recovery_proof import render
        render(samples, Path(sys.argv[3]))
