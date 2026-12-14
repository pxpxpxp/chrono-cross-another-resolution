"""Compare complete R23 and R24 raw clips against a matched blank-digit run."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

from test_ps1_digit_frames24 import U, glyphs, read, visible, identical
from test_ps1_digit_reel23 import CLIPS

SCENE = dict(main='party', serge='status', armor='status', kid='kid',
             equip='gear', elements='elements')


def verify(old, new, blank):
    lookup = glyphs(*(folder/'vfinal/trace' for folder in (old,new,blank)))
    counts = Counter()
    total = 0
    revealed = 0
    for name in CLIPS:
        width = 640 if name in ('slot','memory') else 512
        def clip(root,ver):
            f = root/f'footage/R{ver}-{name}.rgb'
            return np.memmap(f,dtype='<u2',mode='r').reshape(120,240,width)
        a,b = clip(old,23),clip(new,24)
        background = clip(blank,24)
        if name in SCENE:
            # Infer pens from separate GPU samples and identify the actual
            # numeral at each pen on each R23 frame, including timer ticks.
            # Only 1 has a +1 horizontal bearing.
            _,draws = read(old/'vfinal/trace','G2-'+SCENE[name])
            pens = [(x-int(u==U[1]),y) for x,y,u,_ in visible(draws)]
            assert pens and len(pens)==len(set(pens))
            before,after = np.array(background),np.array(background)
            for x,y in pens:
                matched = np.zeros(len(a),int)
                for n,u in enumerate(U):
                    p,q = lookup[u]
                    left = x+int(n==1)
                    area = np.s_[:,y:y+5,left:left+p.shape[1]]
                    hit = np.all(a[area][:,p!=0]==p[p!=0],axis=1)
                    matched += hit
                    if hit.any():
                        count = int(hit.sum())
                        counts[n] += count
                        revealed += count*np.count_nonzero((p!=0)&(q==0))
                        for block,ink in ((before[area],p),(after[area],q)):
                            block[hit] = np.where(ink!=0,ink,block[hit])
                assert np.all(matched==1),(name,x,y,'ambiguous or missing digit')
            identical(before,a,(name,23))
            identical(after,b,(name,24))
        else:
            identical(background,a,(name,23))
            identical(background,b,(name,24))
        changed = np.count_nonzero(a!=b)
        total += changed
        print(name,changed)
    assert set(counts)==set(range(10))
    print(len(CLIPS)*120,'frame pairs,',total,'changed pixels,',revealed,
          'uncovered pixels, zero unexplained differences.')
    print(sum(counts.values()),'digit instances. Samples per digit 0 through 9',
          *(counts[i] for i in range(10)))


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    verify(*map(Path,sys.argv[1:]))
