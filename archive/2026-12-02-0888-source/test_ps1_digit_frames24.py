"""Check all small digit rows against a private, matched zero-ink control."""
from pathlib import Path
import sys

import numpy as np

from test_ps1_digit_frames23 import U, WIDTH, atlas, image, read
from test_ps1_live_caption import SCENES
from test_ps1_preflight18 import write


def glyphs(old, new, blank, tag='G2-status'):
    a,pal = atlas(old,tag)
    b,q = atlas(new,tag)
    c,r = atlas(blank,tag)
    assert np.array_equal(pal,q) and np.array_equal(pal,r),tag
    allowed = np.zeros_like(a,dtype=bool)
    result = {}
    for u,w in zip(U, WIDTH):
        allowed[:,u:u+w] = True
        before,after,empty = (image(page,pal,u,w) for page in (a,b,c))
        assert not np.any(empty),(tag,u,'control ink')
        assert np.all((after!=0).any(axis=1)),(tag,u,'empty row')
        result[u] = before,after
    assert np.array_equal(a[~allowed],b[~allowed]),tag
    assert np.any(a!=b),tag
    return result


def visible(draws):
    # Some ticks reuse the previous buffer.
    return next((frame for frame in reversed(draws) if frame),[])


def identical(prediction, capture, tag):
    error = prediction!=capture
    if error.any():
        raise AssertionError((tag,int(error.sum()),np.argwhere(error)[0]))


def check(old, new, out, blank):
    reference = glyphs(old,new,blank)
    rows = []
    for key in ('G2','G8'):
        for scene in SCENES:
            tag = key+'-'+scene
            a,prev = read(old,tag)
            b,curr = read(new,tag)
            assert prev==curr and a.shape==b.shape,tag
            last = visible(curr)
            assert bool(last)==(scene in ('party','status','kid','gear','elements')),tag
            revealed = 0
            background,draws = read(blank,tag)
            assert prev==draws and background.shape==a.shape,tag
            if last:
                lookup = glyphs(old,new,blank,tag)
                for u in U:
                    assert np.array_equal(lookup[u],reference[u]),(tag,u)
                before,after = background.copy(),background.copy()
                for x,y,u,_ in last:
                    p,q = lookup[u]
                    area = np.s_[y:y+5,x:x+p.shape[1]]
                    before[area][p!=0] = p[p!=0]
                    after[area][q!=0] = q[q!=0]
                    revealed += np.count_nonzero((p!=0)&(q==0))
                identical(before,a,(tag,23))
                identical(after,b,(tag,24))
            else:
                identical(background,a,(tag,23))
                identical(background,b,(tag,24))
            rows.append((key,scene,len(curr),sum(map(len,curr)),len(last),
                         np.count_nonzero(a!=b),revealed))
    write(out,'mode scene frames digit_draws final_digits changed_pixels revealed_background',rows)
    print(len(rows),'snapshots,',sum(r[3] for r in rows),'digit draws,',sum(r[4] for r in rows),
          'final digits,',sum(r[5] for r in rows),'changed pixels,',sum(r[6] for r in rows),
          'uncovered pixels, zero unexplained differences.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    check(*map(Path,sys.argv[1:]))
