"""Compare private US Main name samples against the rendered RGB565 frame."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from string import ascii_letters, digits
import sys

import numpy as np
from cached_text import CHARS
from native_items import descriptor, graphics
from ps1_tracking_pixels import pair_gap
import test_ps1_font_trace as gpu
from test_ps1_live_caption import quads
from test_ps1_preflight18 import atlas, write
from verify_r19 import DISCS

ALPHABET = ascii_letters + digits


def lookup(folder):
    for disc in (1, 2):
        data = next(folder.glob(f'*Disc{disc}.bps')).read_bytes()
        assert sha256(data).hexdigest() == DISCS[disc][1]
        table = graphics(data)[0x8d3c:]
        if disc == 1:
            original = table
        assert table == original
    return {descriptor(table, CHARS[ch])[2]: ch for ch in ALPHABET}


def panels(root, key, ids):
    gpu.root = root / key
    tex, cl = atlas(gpu.root, 'commands.tmp')
    frames = gpu.frames('names.gpu', False)
    scale = 2 if key == 'A1' else 1
    pixels = np.fromfile(gpu.root / 'names.rgb', '<u2').reshape(-1, 20*scale, 144)
    words = (gpu.root / 'names.txt').read_text().splitlines()
    assert len(frames) == len(pixels) == len(words) == 778
    step = 3 - scale
    shapes = defaultdict(set)
    for word, screen, frame in zip(words, pixels, frames):
        q = list(quads(frame))
        assert len(q) == 6*step and not gpu.white(frame)
        row = []
        for i in range(0, len(q), step):
            x, y, w, h, pal, u, v, gain = q[i]
            assert pal == 0x2c20
            ch = ids[u+256*v]
            img = np.zeros((h,w), int)
            for j, (X,Y,W,H,C,U,V,G) in enumerate(q[i:i+step]):
                assert (X,Y,W,C,U,V) == (x,y,w,pal,u,v+j)
                ix = tex[V:V+H*step:step, U:U+w]
                rgb = np.minimum(31, cl*G//128)
                packed = rgb[:,0]*2048 + rgb[:,1]*64 + rgb[:,2]
                img[:H] = np.where(ix > 0, packed[ix], img[:H])
            y += 10*scale
            actual = screen[y-30*scale:y-30*scale+h, x-250:x-250+w]
            mask = img > 0
            assert actual.shape == mask.shape and mask.any()
            assert np.array_equal(actual[mask], img[mask]), (key, word, ch)
            shapes[ch].add((y, img.shape, img.tobytes()))
            if ch in 'Mm':
                bright = ((actual[13 if scale == 2 else 6] >> 5) & 63) >= 28
                assert np.count_nonzero(bright & ~np.r_[False,bright[:-1]]) == 3
            row.append((x, y, img, ch))
        row.sort(key=lambda c:c[0])
        assert word == ''.join(v[-1] for v in row)
        yield word, row
    assert set(shapes) == set(ALPHABET) and all(len(s) == 1 for s in shapes.values())


def bounds(cell):
    y, x = np.where(cell[2])
    return (cell[1]+y.min(), cell[1]+y.max(), len(x))


def check(root, ids, output):
    groups = [list(panels(root, key, ids)) for key in ('A1','R2','R8')]
    count = Counter()
    metrics = {}
    gaps = [{}, {}]
    for (word, ref), (two, cur), (eight, alt) in zip(*groups):
        assert word == two == eight
        for i, (a, b, c) in enumerate(zip(ref, cur, alt)):
            ch = word[i]
            assert b[:2] == c[:2] and np.array_equal(b[2], c[2])
            assert b[1] == a[1]//2 and b[0]-a[0] == word[:i+1].count('t'), (word,i)
            # Occupancy is the union of the two source rows, including odd heights.
            source = a[2] > 0
            merged = np.pad(source, ((0,len(source)%2),(0,0))).reshape(-1,2,source.shape[1])
            assert np.array_equal(merged.any(axis=1), b[2] > 0), ch
            count[ch] += 1
            metrics[ch] = (*bounds(a), *bounds(b))
        for table, row in zip(gaps, (ref, cur)):
            for i, (a,b) in enumerate(zip(row,row[1:])):
                gap = pair_gap(a[:3], b[:3], 1)
                assert gap is not None
                assert table.setdefault(word[i:i+2],gap) == gap
    for table in gaps:
        assert set(table) == {a+b for a,b in product(ALPHABET,repeat=2)}
    assert min(gaps[1].values()) >= 1
    contacts = {p for p,v in gaps[0].items() if v < 1}
    assert len(contacts) == 42 and all(p.endswith('t') for p in contacts)
    rows = []
    for ch in sorted(count):
        after = [gaps[1][ch+b] for b in ALPHABET]
        before = [gaps[1][a+ch] for a in ALPHABET]
        rows.append((ch,count[ch],*metrics[ch],min(before),min(after),
                     sum(p.endswith(ch) for p in contacts),before.count(0)))
    write(output/'ps1-r19-letters.csv',
          'glyph samples stock_top stock_bottom stock_pixels r19_top r19_bottom r19_pixels '
          'min_before min_after stock_touching_before r19_touching_before',rows)
    print('Main, 778 names per boot,',sum(count.values()),'positions per boot.')
    print('Exact visible ink pixels per run, stock and R19',
          *[sum(count[ch]*metrics[ch][i] for ch in count) for i in (2,5)])
    print('Shared-row blank columns over unique directed pairs')
    for label,table in zip(('480i','240p both modes'),gaps):
        print(label,sorted(Counter(table.values()).items()))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    base, out = map(Path, sys.argv[1:])
    check(base/'pairs', lookup(base/'build'), out)
