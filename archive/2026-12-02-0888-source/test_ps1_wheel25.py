"""Compare Disc 1 wheel captures. Usage: test_ps1_wheel25.py stock base [revision] [--top 19|20]."""
from pathlib import Path
import argparse
import numpy as np

# X, V height, U, V of each piece in the unmodified US WIND descriptors.
US = {
    41: [(381, 10, 8, 85)],
    42: [(357, 10, 112, 95), (471, 9, 186, 76)],
    43: [(387, 10, 8, 95)],
    44: [(437, 10, 132, 75)],
    45: [(411, 10, 183, 58), (482, 7, 247, 51)],
    46: [(343, 10, 118, 85), (426, 10, 177, 20)],
}


def read(root, mb, sel, kind, expected_top):
    file = root / f'G{mb}-{sel}'
    stock = kind == 0
    a = np.fromfile(file.with_suffix('.raw'), '<u2').reshape(480 if stock else 240, 512)
    # Isolate the single SPRT or FT4 in stock and its downstream FT4s.
    wanted = US[sel]
    widths = {x: r-x for (x, *_), (r, *_) in zip(wanted, wanted[1:]+[(490,)])}
    parts = {x: [] for x in widths}
    for line in file.read_text().splitlines():
        frame, _, *hex_words = line.split()
        c = [int(w, 16) for w in hex_words]
        assert frame == '0' and c[0] != 0x60ffffff
        op = c[0] >> 24
        if op not in (0x64, 0x2c) or c[2] >> 16 != 0x34f6:
            continue
        x, y = c[1] & 65535, c[1] >> 16
        if x not in widths or y >= 35:
            continue
        if op == 0x64:
            w, h = c[3] & 65535, c[3] >> 16
        else:
            w, h = (c[3] & 65535)-x, (c[5] >> 16)-y
        if w == widths[x]:
            if kind == 2:
                assert op == 0x2c and c[0] == 0x2c808080, (file, x, c)
                assert (c[3] >> 16, c[5] & 65535, c[7] & 65535, c[7] >> 16) == (
                    y, x, x+w, y+h), (file, x, c)
                assert c[4] >> 16 & 31 == 13, (file, x, c)
            parts[x].append((y, h, c[2] & 255, c[2] >> 8 & 255, c[0] & 255))
    top = 35
    for x, h, u, v in wanted:
        cmds = parts[x]
        if stock:
            assert cmds == [(35-h, h, u, v, 128)], (file, x, cmds)
        elif kind == 1:
            assert cmds == [((35-h)//2, h//2, u, v+i, g)
                            for i, g in enumerate((78,128))], (file, x, cmds)
        else:
            if sel == 45 and x == 482:
                v = 49
            assert cmds == [(expected_top-10, 28-expected_top, u, v, 128)], (file, x, cmds)
        assert max(y+height for y,height,*_ in cmds) == (35, 17, 18)[kind], (file, cmds)
        top = min(top, min(t[0] for t in cmds))
    offset = 20 if stock else 10
    return a, offset+top, offset+(35, 17, 18)[kind], parts


def compare(roots, expected_top):
    assert len(roots) in (2,3)
    print('build,selection,x0,x1,frame_y0,frame_y1,packets,lit_underline,changed2,changed8')
    originals, lines = {}, {}
    for kind, root in enumerate(roots):
        for sel in US:
            x = US[sel][0][0]
            images = [read(root, mb, sel, kind, expected_top) for mb in (2,8)]
            a, y, end, packets = images[0]
            b, by, bend, other = images[1]
            assert (y, end, packets) == (by, bend, other)
            assert np.array_equal(a[y:end,x:490], b[y:end,x:490])
            if kind == 0:
                lines[sel] = a[end-1,x:490]
                assert np.all(((lines[sel] >> 5) & 63) == 36), (root, sel)
            elif kind == 1:
                originals[sel] = images
            else:
                assert np.array_equal(lines[sel], a[end-1,x:490]), (root, sel, 'underline')
            counts = []
            if kind == 2:
                for (a1,y1,_,_), (a2,y2,_,_) in zip(originals[sel], images):
                    delta = a1 != a2
                    counts.append(int(delta.sum()))
                    delta[min(y1,y2):end,x:490] = False
                    assert not delta.any(), (root, sel, 'outside title', int(delta.sum()))
            lit = int((((a[end-1,x:490] >> 5) & 63) >= 32).sum())
            print(root.name,sel,x,490,y,end,sum(map(len,packets.values())),lit,
                  *(counts or ['','']),sep=',')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('roots', nargs='+', type=Path)
    cli.add_argument('--top', choices=(19,20), default=19, type=int)
    args = cli.parse_args()
    compare(args.roots, args.top)
