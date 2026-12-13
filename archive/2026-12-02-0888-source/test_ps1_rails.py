"""Check the stock tuple of every slot, both storage paths and the R13 sampler."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import sys

import verify_r13
import verify_r14
from ps1_bars import CALLERS, OVERLAY, STEM, CHECK_LOAD, modules
from test_ps1_bars import disc, bars, exercise, indexed, mixed, test_renderer


def check(parent, r13, candidate, clean, d):
    p,m,n,code,gfx = disc(parent,candidate,clean,d,original_origins=True)
    patch = (r13/STEM.format(13,d)).read_bytes()
    assert sha256(patch).hexdigest()==verify_r13.DISCS[d][1]
    q = (candidate/STEM.format(14,d)).read_bytes()
    assert sha256(q).hexdigest()==verify_r14.DISCS[d][1]
    a,b,c = (modules(t) for t in (p,patch,q))
    assert b[:3]==c[:3] and a[1:3]==b[1:3]
    changes = {i for i,(x,y) in enumerate(zip(b[3],c[3],strict=True)) if x!=y}
    assert changes == {pc-OVERLAY for pc in CALLERS}
    assert all(unpack_from('<I',c[3],pc-OVERLAY)[0]==old for pc,(old,_) in CALLERS.items())
    assert a[3][:CHECK_LOAD]==c[3][:CHECK_LOAD] and a[3][CHECK_LOAD+8:]==c[3][CHECK_LOAD+8:]
    print('R13 to R14, all five origins per menu restored at',*[hex(i+OVERLAY) for i in sorted(changes)])
    return p,m,n,code,gfx


if __name__=='__main__':
    base,prior,new,us1,us2=map(Path,sys.argv[1:])
    p,m,n,code,gfx=check(base,prior,new,us1,1)
    assert check(base,prior,new,us2,2)[1:]==(m,n,code,gfx)
    bars(m,n)
    test_renderer(n,gfx)
    exercise(n,gfx,positional_lift=False)
    indexed(p,m,n,code,gfx,'R12/R14')
    mixed(m,n)
