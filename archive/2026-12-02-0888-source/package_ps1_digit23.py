"""Package the private US R23 stat digit revision with verified standalone patches."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r23 import DISCS, TARGET

NAME = 'Chrono_Cross_PS1_Layout_240p_R23'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R23  /  US 240p  /  PRIVATE TEST

R23 restores the bright upper strokes of small 0, 2, 3, 6, 8 and 9.
The correction follows that digit strip into the timer and gold counter.
Only 11 texture samples change. Number positions, HP digits, R22 Key Items
indents, R21 card text and R19 preload are unchanged. The close 26 pair
and tight clearance between INNATE and the gauge remain under review.

""" + INSTALL.replace('R13','R23').replace('r13','r23') + """Patched BIN SHA-256, Disc 1 then Disc 2
""" + TARGET[1] + '\n' + TARGET[2] + """

Testing
The US pair reproduced from R22 and the two clean images. PCSX-ReARMed
interpreter, HLE and PEOPS reached both slots and empty-card prompts
on each disc in 2 MiB and experimental 8 MiB. In the usual timed run,
Continue to slot selection took 68 and 67 steps on 2 MiB and 69 on
8 MiB for both discs. As in R19, early input can wait longer. Expanded
preload shifts some work to the opening logos. Disc 1 passed repeated
Status returns, four Key Items returns and a reopen in both modes.

For hardware testing
Keep R22 and R21 as separate fallbacks. Back up the card first.
Check cold boot, quick Start and Continue, then both card slots.
Try an existing save, enter and leave Status and Equipment repeatedly,
then check return to the field. Report disc, RAM, core or drive and last
responsive screen for a stall. Real saves, disc swapping, Disc 2 gameplay,
MiSTer and original hardware remain unverified. No game image is included.
"""

if __name__=='__main__':
    folder,output=map(Path,sys.argv[1:])
    package(folder,output,name_prefix=NAME,readme=README,checker='verify_r23.py',hashes=DISCS)
