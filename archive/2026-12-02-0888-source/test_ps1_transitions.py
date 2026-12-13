"""Check private, unscaled RGB565 clips and PEOPS draws, including repeated frames."""
import sys
from pathlib import Path
import numpy as np

# Frames in each 128-frame clip, zero based. First X sample is frame 8.
# The spans include the bright text only. A dim or black pass can follow.
CASES = {
    "status": {2: (list(range(13,51))+[52], 54, 0), 8: (list(range(13,73))+[74], 76, 0)},
    "equip": {2: (list(range(13,21)), 22, 1), 8: (list(range(13,21)), 22, 1)},
    "use": {2: (list(range(12,16)), 22, 9), 8: (list(range(12,15)), 45, 32)},
}


def clip(tag):
    a = np.memmap(root / (tag+".rgb"), "<u2", mode="r")
    return a.reshape(15 if tag.endswith("name") else 128, 480 if tag[0]=="A" else 240, 512)


def runs(tag):
    hits = []
    with (root / tag).open() as log:
        for row in log:
            f, page, op, *args = row.split()
            if op == "60ffffff":
                hits.append((int(f), int(args[0],16), int(args[1],16)))
    return hits


def mask(events):
    # GP0 coordinates are relative to the active 220-line region.
    a = np.zeros((240,512),bool)
    first = events[0][0]
    for f, pos, size in events:
        if f!=first:
            continue
        x,y = pos & 65535, (pos >> 16) + 10
        w,h = size & 65535, size >> 16
        assert 0 < w <= 16 and 0 < h <= 16 and x+w <= 512 and y+h <= 240
        a[y:y+h,x:x+w] = True
    return a


def replay(folder, tag, start, frames):
    import zstandard
    meta = np.loadtxt(folder / (tag+".tsv"),dtype=int)
    ids = np.maximum.accumulate(meta[:,0]*(meta[:,5]!=0))
    dec = zstandard.ZstdDecompressor()
    with (folder / (tag+".z")).open("rb") as f:
        for i,img in enumerate(frames):
            _, _, w, h, offset, length, _ = meta[ids[start+i]]
            f.seek(offset)
            raw = dec.decompress(f.read(length))
            assert (h,w)==img.shape and img.tobytes()==raw,(tag,start+i)


def check(folder):
    for scene in ("status","equip","use","name"):
        assert not runs("A2-"+scene)
    for mb,stem in ((2,"F6"),(8,"G5")):
        f,p = "F%d-"%mb, "P%d-"%mb
        for scene, tables in CASES.items():
            bright, end, probe_black = tables[mb]
            a,b = clip(f+scene), clip(p+scene)
            assert not runs(p+scene)
            m = mask(runs(f+scene))
            # A draw does not equal a displayed frame. Reconstruct every
            # white rectangle and locate the union in the actual scanout.
            shown = np.flatnonzero(np.all(a[:,m]==0xffdf,axis=1)).tolist()
            assert shown==bright and not np.any(np.all(b[:,m]==0xffdf,axis=1))
            # Heading, party cards, commands and clock/currency. Use has
            # only one white command (Allocate). The selected Use is amber.
            boxes = [(330,17,498,30),(253,30,469,157),(250,160,393,219),(18,190,235,222)]
            counts = [int(m[y:t,x:r].sum()) for x,y,r,t in boxes]
            assert counts[0] == {"status":277, "equip":229, "use":270}[scene]
            assert counts[2] == {"status":515, "equip":529, "use":93}[scene]
            assert all(counts) and sum(counts)==m.sum()
            changed = np.flatnonzero(np.any(a!=b,axis=(1,2))).tolist()
            assert changed==list(range(bright[0],end))
            black = [int(np.sum(~np.any(c,axis=(1,2)))) for c in (a,b)]
            assert black==[{"status":0,"equip":1,"use":2}[scene],probe_black]
            print(mb, "MiB", scene, "white pixels", int(m.sum()), "bright frames", len(shown),
                  "full black R15/probe", *black, "equal again from", end)
            if folder and scene!="use":
                start = 379 if scene=="status" else 1563
                cut = 3 if scene=="status" else 5
                rows = [r.split() for r in (folder / ("ram%d"%mb) / "data.txt").read_text().splitlines()]
                left,right,lo,hi = rows[cut][1:5]
                assert left=="A6race" and right==stem+"race"
                assert int(lo)<=start and start+len(a)<=int(hi)
                replay(folder,left,start,clip("A2-"+scene))
                replay(folder,right,start,a)
                first = sum(int(r[4])-int(r[3]) for r in rows[:cut])+start-int(lo)+shown[0]
                assert first==(1307 if scene=="status" else 1851)
                print("  128 exact pairs, first bright reel frame", first, "at %.3f s"%(first/60))
        name = clip(f+"name")
        m = mask(runs(f+"name"))
        assert all((frame==0xffdf).sum()==2410 and not np.any((frame==0xffdf)&~m) for frame in name)
        assert not runs(f+"allocate")
        assert len(clip(f+"allocate"))==128
        print(mb, "MiB name grid, 2410 visible whites in all 15 frames. No white runs in Allocate control.")


if __name__=="__main__":
    root = Path(sys.argv[1])
    check(Path(sys.argv[2]) if len(sys.argv)>2 else None)
