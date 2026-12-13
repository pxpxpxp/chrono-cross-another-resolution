"""Package the pinned US R18 standalone pair and read-only checker."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r18 import DISCS, TARGET

NAME = 'Chrono_Cross_PS1_Layout_240p_R18'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R18  /  US 240p  /  PRIVATE TEST

R18 restores the original US proportions and starting positions of Weapon,
Armor and Accessories in Status and Equipment, including the Weapons list.
The lettering uses the original heading art fitted to 240p. R17 item names,
baselines, menu transitions and loading code are unchanged.
Keep R17 as the fallback.

""" + INSTALL.replace('R13','R18').replace('r13','r18') + """Patched BIN SHA-256, Disc 1 then Disc 2
""" + TARGET[1] + '\n' + TARGET[2] + """

Checks and limits
Both US patches rebuilt identically from clean inputs and the R17 pair.
On Disc 1, all 37 heading crops were closer to the original in RGB error
after averaging pairs of original scanlines. Fine 480i detail still differs.
Across 990 paired 2 MiB frames, only the headings changed from R17.
PCSX-ReARMed, HLE, interpreter, PEOPS. Both discs reached Continue and
empty-card prompts in 2 MiB and experimental 8 MiB configurations.
Disc 1 passed six Status returns and a final reopen per configuration.
Disc 2 gameplay, swaps, saves, MiSTer and original hardware are unverified.
No disc images, saves or emulator states are included.
"""

if __name__=='__main__':
    folder,output=map(Path,sys.argv[1:])
    package(folder,output,name_prefix=NAME,readme=README,checker='verify_r18.py',hashes=DISCS)
