"""Exercise the R5 local input checker against controlled buffers, never a retail validation."""
from pathlib import Path
import io
import sys
from hashlib import sha256

import verify_r5
from ps1_tracking import Inferred,STEM
from test_origins import modules


def check(old,new):
    for disc,(clean,patch) in verify_r5.DISCS.items():
        p=(old/STEM.format(4,disc)).read_bytes()
        b=(new/STEM.format(5,disc)).read_bytes()
        assert sha256(b).hexdigest()==patch
        src=Inferred(p,modules(p)[3])
        data=bytearray(936*2352)
        for lba,sector in src.known.items():
            data[lba*2352:(lba+1)*2352]=sector
        verify_r5.check_sectors(io.BytesIO(data))
        for lba in src.known:
            for pos in (16,24,2072,2351):
                i=lba*2352+pos
                data[i]^=1
                try:
                    verify_r5.check_sectors(io.BytesIO(data))
                except ValueError as e:
                    assert str(lba) in str(e)
                else:
                    raise AssertionError('Corrupt source accepted')
                data[i]^=1
        print('US disc',disc,'BPS SHA-256 matched. Synthetic input check rejected eight mutations.')
    print('No retail image available. Clean input hashes and both sector predictions still need a real run.')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
