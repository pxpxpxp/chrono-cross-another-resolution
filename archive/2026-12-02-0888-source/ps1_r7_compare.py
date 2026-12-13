"""Measure registered rows, emit private acquisition data for the R7 comparison film."""
import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from string import ascii_letters

import numpy as np

from cached_text import CHARS, extract
from native_items import descriptor, Native
from ps1_alignment import VIEWS, source
from ps1_custom_rows import custom
from ps1_reference_cells import trace
from ps1_trials import VIDEO, read
from test_ps1_controller import Frame, Pen, STEM, controller, load, rows
from test_ps1_margins import box, union

SHOTS = {'field': 74.1, 'battle': 76.8, 'custom': 69.0, 'items': 65.8}


def table(file, header, records):
    with file.open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(records)


def registered(code, gfx, banks, name):
    """Return logical text groups in pen order, before conversion to the 240p grid."""
    if name in ('field', 'battle'):
        return rows(controller(code, gfx).go(int(name == 'battle'), controller=0))
    if name == 'custom':
        return rows(custom(code, gfx))
    if name == 'items':
        nt = Native(code, b'', 4, 0, 0, 0)
        cmds = nt.trace(gfx, banks[4], 9)[0]
        starts = [i for i, cmd in enumerate(cmds) if not i or
                  (cmd[1] & 65535) < (cmds[i-1][1] & 65535)] + [len(cmds)]
        assert len(starts) == 4
        return [cmds[i:j] for i, j in zip(starts, starts[1:])]
    out = []
    for key, x, y, label in VIEWS:
        if key != name:
            continue
        if label.startswith('Made'):
            cmds = Native(code, b'', 3, 0, 0, 0).trace(gfx, banks[3], 35)[0]
        else:
            pen = Pen(code, b'', 0 if key == 'party' else 3, 0, 0, 0)
            pen.setup(gfx)
            word = ''.join(chr(32+CHARS[ch]) for ch in label)
            shift = x-1-32 + ((y-4-64) << 16)
            cmds = [tuple(v if i%2 == 0 else v+shift for i, v in enumerate(cmd))
                    for cmd in pen.case(word, 0x801d57c4)[2]]
        assert len(cmds) == len(label.replace(' ', ''))
        out.append(cmds)
    assert out
    return out


def check_letters(code, main, gfx, out, counts, evidence):
    # Compare isolated cells on the two pen routes, then inspect the actual
    # vertical samples including the last underlay-only row on odd heights.
    pen = Pen(code, b'', 5, 0, 0, 0)
    pen.setup(gfx)
    frame = Frame(main, b'', 5, 0, 0, 0)
    ledger = []
    for ch in sorted(ascii_letters):
        a = pen.case(ch, 0x801d5c04)
        b = pen.case(chr(32+CHARS[ch]), 0x801d57c4)
        assert a == b and a[1] == [CHARS[ch]]
        cmd, = a[2]
        _, _, uv, clut, w, h, _ = descriptor(gfx[0x8d3c:], CHARS[ch])
        assert cmd[2] == uv | clut << 16
        assert union(list(map(box, frame.draw([cmd])))) == (32, 32, 32+w, 32+(h+1)//2)
        assert trace(frame, cmd) == [[64, list(range(0, h, 2))], [128, list(range(1, h, 2))]]
        ledger.append((ch, w, h, (h+1)//2, h//2, counts[ch], evidence[ch]))
    table(out/'letters.csv', 'letter width original_h rows240 bright_rows instances sampled_ink', ledger)
    print('All 52 letters on both pen paths, shared US overlay and converter.')
    print('No registered instance:', ''.join(ch for ch in sorted(ascii_letters) if not counts[ch]))
    print('M/m observed:', counts['M'], counts['m'])


def measure(data, banks, video, out):
    stock, (main, _, _, code), _, gfx = data
    ids = {descriptor(gfx[0x8d3c:], CHARS[ch])[2]: ch for ch in ascii_letters}
    counts, evidence, summary = Counter(), Counter(), []
    for name in (*SHOTS, 'equipment', 'party'):
        archive = name not in SHOTS
        if archive:
            rgb = source(name)
        else:
            rgb = read(SHOTS[name], video)
        (out/(name+'.rgb')).write_bytes(rgb.tobytes())
        if archive:
            grid = rgb
        else:
            xx = ((np.arange(512)+0.5)*640/512).astype(int)
            yy = ((np.arange(432)+0.5)*480/432).astype(int)
            grid = rgb[np.ix_(yy, xx)]
        mode = {'equipment': 3, 'party': 0, 'items': 4}.get(name, 5)
        frame = Frame(main, b'', mode, 0, 0, 0)
        a, b = [registered(c, gfx, banks, name) for c in (stock, code)]
        assert len(a) == len(b)
        layers = []
        for j, (left, right) in enumerate(zip(a, b)):
            assert len(left) == len(right)
            cells = []
            gaps = []
            for i, (p, q) in enumerate(zip(left, right)):
                assert p[::2] == q[::2] and p[1] >> 16 == q[1] >> 16
                ch = ids.get(q[2] & 65535)
                dx, dy = (1, 4) if archive else (0, 0)
                sx, sy = (p[1] & 65535)+dx, (p[1] >> 16)+dy
                w, h = (p[3] & 65535)-(p[1] & 65535), (p[5]-p[1]) >> 16
                tx, ty, r, z = union(list(map(box, frame.draw([q]))))
                assert r-tx == w and z-ty == (h+1)//2
                passes = trace(frame, q)
                assert sorted(sum([s for _, s in passes], [])) == list(range(h))
                if i:
                    gap = tx-(right[i-1][3] & 65535)
                    assert gap in (1, 5), (name, j, i, gap)
                    gaps.append(gap)
                level = p[0] & 255
                sample = grid[sy:sy+h, sx:sx+w].astype(float)
                if name == "equipment" and j == 1 and ch == "y":
                    sample = grid[344:344+h, 387:387+w].astype(float)
                assert sample.shape == (h, w, 3)
                # Selected Customize options have an orange ground. Use blue
                # to keep the highlight itself out of the neutral ink mask.
                tone = sample[:, :, 2] if level == 112 else sample.mean(axis=2)
                cut = {64: 67, 112: 84, 128: 88}[level]
                if ch:
                    counts[ch] += 1
                    evidence[ch] += int(np.any(tone >= cut))
                cells.append([sx, sy, w, h, tx+dx, ty+dy//2, passes, level, cut, ch, q[2]])
            layers.append(cells)
            summary.append([name, j, len(cells), left[0][1] & 65535, left[-1][3] & 65535,
                            right[0][1] & 65535, right[-1][3] & 65535, left[0][1] >> 16,
                            cells[0][5]-dy//2, gaps.count(1), gaps.count(5)])
        print(name, len(layers), 'runs,', sum(map(len, layers)), 'cells')
        (out/(name+'.json')).write_text(json.dumps(layers))
    table(out/'runs.csv', 'menu run cells ref_x ref_end r7_x r7_end ref_y r7_y gap1 gap5', summary)
    print('Letters with detectable samples:', sum(evidence.values()), 'of', sum(counts.values()))
    check_letters(code, main, gfx, out, counts, evidence)


def check(r2, r6, r7, video, out):
    assert sha256(video.read_bytes()).hexdigest() == VIDEO
    out.mkdir(exist_ok=True)
    data = load(r2, r6, r7)
    a, b = [extract((r7/STEM.format(7, d)).read_bytes()) for d in (1, 2)]
    assert a == b
    measure(data, a, video, out)


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
