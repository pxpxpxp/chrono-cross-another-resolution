"""Private R24 matching runs, R22 paragraphs and R23 return and loading checks."""
from pathlib import Path
import sys

from test_ps1_digit_frames24 import check
from test_ps1_digit_returns23 import returns, other
from test_ps1_digit_reel24 import verify


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    work,stock,prev,out=map(Path,sys.argv[1:])
    check(prev/'vfinal/trace',work/'vfinal/trace',out/'ps1-r24-frames.csv',work/'blank/vfinal/trace')
    returns(work)
    other(stock,prev/'vfinal',work/'vfinal')
    verify(prev,work,work/'blank')
