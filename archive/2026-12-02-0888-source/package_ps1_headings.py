"""Package the two pinned R15 standalone patches and a local read-only verifier."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r15 import DISCS

NAME = 'Chrono_Cross_PS1_Layout_240p_R15'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R15  /  US 240p  /  PRIVATE TEST

Weapon, Armor and Accessories have clearer strokes at 240p in Status
and Equipment. The right-hand Weapons label includes the matching s.
Item names, their underlines, the native font and the green bars keep
their R14 appearance. Keep R14 as a fallback.

""" + INSTALL.replace('R13','R15').replace('r13','r15') + """Patched BIN SHA-256, Disc 1 then Disc 2
c95a57ae01a80de31c550591a299b887abe78ae97d35df03249707ee98c219b4
8e6803877d619459181c9b32676f4dfc1a73ab951f3ab8002f178cd8e50d686c

Checks and limits
Both patches rebuilt on the host and applied to clean US discs.
PCSX-ReARMed with 2 MiB of RAM reached Status and Equipment on Disc 1
and passed six menu returns. The filled accessory slots used temporary
RAM values. Disc 2 reached Continue and the memory card selector only.
Disc 2 gameplay, swapping, 8 MiB, load times and hardware are untested.
No disc images, cards or states are included.
"""

if __name__ == '__main__':
    folder, output = map(Path, sys.argv[1:])
    package(folder, output, name_prefix=NAME, readme=README, checker='verify_r15.py', hashes=DISCS)
