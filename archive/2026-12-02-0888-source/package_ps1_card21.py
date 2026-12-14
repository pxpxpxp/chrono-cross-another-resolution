"""Package the private US R21 card sampler with verified standalone patches."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r21 import DISCS, TARGET

NAME = 'Chrono_Cross_PS1_Layout_240p_R21'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R21  /  US 240p  /  PRIVATE TEST

On Continue, S and O in SLOT now line up with L and T. C and U also
use the same seven visible rows. R20's E, L and digit fixes stay in
place. The changes are confined to the title card text converter.
The in-game selector, save handling and R19 preload are unchanged.

""" + INSTALL.replace('R13','R21').replace('r13','r21') + """Patched BIN SHA-256, Disc 1 then Disc 2
""" + TARGET[1] + '\n' + TARGET[2] + """

Testing
The US pair reproduced from R20 and the two clean images. PCSX-ReARMed
interpreter, HLE and PEOPS reached both slots and empty-card prompts
on each disc in 2 MiB and experimental 8 MiB. In the usual timed run,
Continue to slot selection took 68 and 67 steps on 2 MiB and 69 on
8 MiB for both discs. As in R19, early input can wait longer. Expanded
preload shifts some work to the opening logos. Disc 1 passed repeated
Status returns and a reopen in both modes.

For hardware testing
Keep R20 and R19 as separate fallbacks. Back up the card first.
Check cold boot, quick Start and Continue, then both card slots.
Try an existing save, enter and leave Status and Equipment repeatedly,
then check return to the field. Report disc, RAM, core or drive and last
responsive screen for a stall. Real saves, disc swapping, Disc 2 gameplay,
MiSTer and original hardware remain unverified. No game image is included.
"""

if __name__=='__main__':
    folder,output=map(Path,sys.argv[1:])
    package(folder,output,name_prefix=NAME,readme=README,checker='verify_r21.py',hashes=DISCS)
