"""Run on the private trace/ directory from capture_ps1_font.cpp. No disc or media exports."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np


def pixels(name):
    a = np.fromfile(root / (name + ".raw"), "<u2")
    return a.reshape(480 if name.startswith("A") else 240, -1)


def page(name, x):
    words = np.fromfile(root / (name + ".vrm"), "<u2").reshape(512, 1024)
    return sha256(words[:160, 64*x:64*(x+1)].tobytes()).hexdigest()


def frames(name, steady=True):
    out = defaultdict(list)
    for line in (root / name).read_text().splitlines():
        frame, mode, *cmd = line.split()
        out[int(frame)].append(tuple(int(x, 16) for x in cmd))
    if steady:
        assert sorted(out) == list(range(15)), name
    return list(out.values())


def white(commands):
    return [c for c in commands if c[0] == 0x60ffffff]


def quads(commands, clut, start=0):
    # Ignore unused high halves of the bottom UV words. Keep x, y and all UVs.
    return sorted((c[1] & 65535, c[1] >> 16, c[3] & 65535, c[7] >> 16,
                   *(c[i] & 65535 for i in (2, 4, 6, 8)))
                  for c in commands if c[0] >> 24 == 0x2c and c[2] >> 16 == clut
                  and c[1] >> 16 >= start)


def half(c):
    x, y, r, b, *uv = c
    return (x, y // 2, r, b // 2, *uv)


def check_card():
    for group in ("A1", "A2", "F1", "F2", "F8"):
        seen = set()
        for cmds in frames(group + "-choice", steady=False):
            assert not white(cmds)
            for c in cmds:
                if c[0] >> 24 in (0x64, 0x2c) and c[2] >> 16 == 0x7e00:
                    seen.add((c[1] & 65535, (c[1] >> 16) // (2 if group[0]=="A" else 1), c[2] & 65535))
        assert seen == {(0,135,0x2000), (0,151,0x4000)}, (group, seen)
    print("New Game and Continue use two texture strips at the expected positions")
    digest = page("A1-selector", 15)
    print("US glyph page, 64 x 160 VRAM words", digest)
    expected = {"selector": (766, 59), "second": (766, 59),
                "empty1": (521, 35), "empty2": (523, 35)}
    for screen, (runs, count) in expected.items():
        title = "A1-" + screen
        clean = quads(frames(title)[0], 0x2c3c)
        assert len(clean) == count
        for group in ("A1", "A2", "F1", "F2", "F8", "P1", "P2", "P8"):
            name = group + "-" + screen
            assert page(name, 15) == digest
            for cmds in frames(name):
                glyphs = quads(cmds, 0x2c3c)
                lines = white(cmds)
                if group.startswith("F"):
                    assert len(lines) == runs
                    assert all(1 <= c[2] & 65535 <= 5 and c[2] >> 16 == 1 for c in lines)
                    assert glyphs == [half(c) for c in clean if c[4] == 0x0e2c]
                else:
                    assert not lines
                    assert glyphs == (clean if group.startswith("A") else [half(c) for c in clean]), name
        print(screen, "R15 white runs", runs, "R15 textured glyphs",
              sum(c[4] == 0x0e2c for c in clean), "PS1 and probe glyphs", count)
    for group in ("A1", "F1", "P1", "A2", "F2", "P2", "F8", "P8"):
        a = pixels(group + "-selector")
        # Exclude the ellipsis and cursor. Use the same green threshold in all runs.
        y, bottom = ((353, 370) if len(a) == 480 else (176, 186))
        bright = ((a[y:bottom] >> 5) & 63) >= 40
        last = int(np.nonzero(bright[:, 146:429])[1].max()) + 146
        dot = int(np.nonzero(bright[:, 429:443])[1].min()) + 429
        assert (last, dot) == (353 if group[0] == "F" else 426, 430)
        print(group, "blank columns before dots", dot - last - 1)
    for group in ("F1", "F2", "F8"):
        mask = np.zeros((240,640), bool)
        for _, pos, size in white(frames(group + "-selector")[0]):
            x, y = pos & 65535, (pos >> 16) + 10
            mask[y, x:x+(size & 65535)] = True
        assert mask.sum() == 1019
        assert np.array_equal(mask, pixels(group + "-selector") == 65503)
    print("1019 visible bright pixels reproduced from R15 selector runs")


def check_game():
    clean = quads(frames("A1-selector")[0], 0x2c3c)
    for name in ("A1-gamecard", "F1-gamecard"):
        assert page(name, 10) == page("A1-selector", 15)
        for cmds in frames(name):
            q = quads(cmds, 0x2c28, 332 if name.startswith("A") else 166)
            if name.startswith("A"):
                assert q == clean
            else:
                # For each original glyph, R4 starts the two UV passes one row apart.
                keys = sorted((x, y, r, u) for x,y,r,b,u,*_ in q)
                assert keys == sorted((x,y//2,r,u+delta) for x,y,r,b,u,*_ in clean
                                      for delta in (0, 256))
    print("59 title glyphs match game selector, 118 R15 in-game passes")
    for screen in ("party status kid gear elements allocate items customize controller load gamecard").split():
        frames15 = frames("F1-" + screen)
        assert all(not white(cmds) for cmds in frames15)
        print("R15", screen, "15 samples without the title white-run signature")


def reels(folder):
    # Scan the native RGB565 inputs to both edits, including repeated frames.
    import zstandard
    dec = zstandard.ZstdDecompressor()
    ref = pixels("F1-selector")[177:215,146:393] == 65503
    for mb, start in ((2, 960), (8, 1118)):
        matches = []
        n = 0
        for row in (folder / ("ram%d" % mb) / "data.txt").read_text().splitlines():
            _, left, name, first, stop, *_ = row.split()
            for stem in (left, name):
                table = np.loadtxt(folder / (stem + ".tsv"), dtype=int)
                ids = np.maximum.accumulate(table[:,0]*(table[:,5] != 0))
                prev = None
                with (folder / (stem + ".z")).open("rb") as rgb:
                    for j in range(int(first), int(stop)):
                        idx = ids[j]
                        if idx != prev:
                            _, _, w, h, off, size, _ = table[idx]
                            rgb.seek(off)
                            frame = np.frombuffer(dec.decompress(rgb.read(size)), "<u2").reshape(h,w)
                            hit = frame.shape == (240,640) and np.array_equal(frame[177:215,146:393] == 65503, ref)
                            prev = idx
                        if hit:
                            assert stem == name
                            matches.append(n+j-int(first))
            n += int(stop)-int(first)
        assert n == 3000 and matches == list(range(start,1215))
        print(mb, "MiB reel, matching zero-based frames", start, "to 1214 inclusive")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    check_card()
    check_game()
    if len(sys.argv)>2:
        reels(Path(sys.argv[2]))
