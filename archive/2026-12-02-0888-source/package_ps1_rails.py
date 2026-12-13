"""Build the private R14 pair using the same explicit file selection as R13."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r14 import DISCS


NAME = 'Chrono_Cross_PS1_Layout_240p_R14'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R14  /  US 240p  /  PRIVATE TEST

The underlined names in Status are back at R12 height. Equipment also
uses the original PS1 name origins in all five rows. The y in Mythril
Mail meets the line again, as do the g tails in Mythril Dagger. At half
height the rail can meet the last bright pixel of a lowercase tail.
R13 remains available for those who prefer more clearance. R14 keeps
the R13 green bars, R12 Elements badge and the native font.

""" + INSTALL.replace('R13','R14').replace('r13','r14') + """Patched BIN SHA-256, Disc 1 then Disc 2
561f01fb1da57c8b0d4f937031d735f962000156af375e98b602230b4d9c53af
7e0a5f43de39fd21621e581542ceb79768534a39025c68c6a3f6694214e17e09

Checks and limits
Both US patches verified against clean sources. PCSX-ReARMed in 2 MB
mode reached Status and Equipment on Disc 1. Six field return cycles
passed. The accessory sweep used temporary test equipment in RAM.
Disc 2 booted to Continue and the memory card selector. No Disc 2
gameplay, disc swap, loading benchmark, 8 MB or hardware test.
No game images, states or memory cards are included.
"""


if __name__ == '__main__':
    folder, output = map(Path, sys.argv[1:])
    package(folder, output, name_prefix=NAME, readme=README, checker='verify_r14.py', hashes=DISCS)
