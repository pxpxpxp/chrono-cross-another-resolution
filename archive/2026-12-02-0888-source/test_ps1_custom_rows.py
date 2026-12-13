"""Step labels, status, actual selection bars and both prefix lengths."""
from pathlib import Path
from itertools import product
import sys

from ps1_custom_rows import custom
from test_ps1_controller import Frame, load, pieces, rows
from test_ps1_margins import area, box, union
from test_recovery import packet

BITS = (4, 8, 1, 2, 0x100, 0x200, 0x400, 0x800)


def check(data):
    stock, (main, _, _, code), _, gfx = data
    fr = Frame(main, b'', 5, 0, 0, 0)
    states = 0
    samples, gaps, clear = 0, [], []
    for flags, active, stick in product((0, sum(BITS), *BITS), range(2), range(2)):
        ref, test = [custom(c, gfx, flags, active, stick) for c in (stock, code)]
        assert ref.tokens == test.tokens and len(test.tokens) == 24
        assert ref.messages == test.messages == list(range(83, 91))
        assert ref.gcalls == test.gcalls and ref.bars == test.bars
        groups = rows(test)
        assert len(groups) == len(rows(ref)) == 25
        cells = []
        for i, (old, new) in enumerate(zip(rows(ref), groups)):
            assert len(old) == len(new)
            assert all(u[::2] == v[::2] and u[1] >> 16 == v[1] >> 16 for u, v in zip(old, new))
            assert all((v[1] & 65535)-(u[3] & 65535) in (1, 5) for u, v in zip(new, new[1:]))
            placed = fr.draw(new)
            assert len(placed) == 2*len(new)
            rect = union(list(map(box, placed)))
            assert not any(area(rect, b) for b in cells)
            cells.append(rect)
            samples += len(new)
        art = []
        for x, y, _, n in test.gcalls:
            for _, rec in pieces(gfx, n):
                art.extend(fr.draw(packet(rec, x, y, True)))
        assert all(not area(box(cmd), rect) for cmd in art if len(cmd) == 9 for rect in cells)
        bars = fr.draw(test.bars)
        assert len(bars) == 6+active*2
        for i in range(8):
            first = cells[3*i]
            label = first if i != 7 else cells[22]
            left, right = cells[3*i+1+(i == 7):3*i+3+(i == 7)]
            y = 30+12*i
            assert first[:2] == (96 if i == 5 else 72, y)
            assert left[:2] == (278, y) and right[:2] == (376, y)
            if i == 7:
                assert label[1] == y and label[0]-first[2] == 5
                assert label[0] == (112 if stick else 106)
            gaps.append(left[0]-label[2])
            assert label[2] < left[0] and left[2] < right[0] and right[2] < 461
            if i >= len(bars):
                continue
            bar = bars[i]
            x1, y1, x2, y2 = bar[1] & 65535, bar[1] >> 16, bar[4] & 65535, bar[4] >> 16
            selected = right if flags & BITS[i] else left
            assert (x1, y1, x2, y2) == (selected[0]-1, y-1, selected[0]+81, y+9)
            # A g in both Digital and Analog extends past the selection fill.
            # Its source cell already does so. Check parity against the 480i pen.
            opt = 3*i+1+(i == 7)+bool(flags & BITS[i])
            tail = max(cmd[5] >> 16 for cmd in rows(ref)[opt])-(ref.bars[i][4] >> 16)
            assert selected[3]-y2 == (tail+1)//2
            assert selected[3]-y2 == (1 if i == 7 else -1)
            clear.append(x2-selected[2])
        states += 1
    print(states, 'host states,', samples, 'glyphs with matching reference UV and input Y.')
    print('Each state includes the 24 token fields and a separate Left or Right prefix.')
    print('Minimum gap from label to option', min(gaps), 'active columns.')
    print('Smallest selected right inset', min(clear), 'columns. No frame or icon intersections.')
    print('Digital and Analog g bounds extend one row below the fill, matching two source rows.')
    print('Injected origin, device and mapping. No live render, input or return test.')


if __name__ == '__main__':
    check(load(*map(Path, sys.argv[1:])))
