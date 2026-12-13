"""Package the pinned US R17 standalone pair and read-only checker."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r17 import DISCS, TARGET

NAME = 'Chrono_Cross_PS1_Layout_240p_R17'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R17  /  US 240p  /  PRIVATE TEST

R17 refines the original menu captions in Status, Equipment, Profile,
Key Items, Elements, Customize and Controller. The original US alphabet,
R5 lowercase t spacing, restored gear baselines, R15 gear headings and
R16 transition and card code remain intact. Keep R16 as a fallback.

""" + INSTALL.replace('R13','R17').replace('r13','r17') + """Patched BIN SHA-256, Disc 1 then Disc 2
""" + TARGET[1] + '\n' + TARGET[2] + """

Checks and limits
Both BPS files rebuilt identically from R16 and clean US inputs.
The fixed captions use both source rows where possible. Some 480i stroke
detail and fine rules still differ. The original M.RES. gap is widened
by one column, and lowercase t spacing can extend a word.
PCSX-ReARMed, HLE, interpreter, PEOPS. Both discs reached Continue and
empty-card prompts in 2 MiB and experimental 8 MiB configurations.
Disc 1 passed six Status returns and a final reopen per configuration.
Some text, full inventories, occupied cards, saves, Disc 2 gameplay,
swaps, MiSTer and original hardware are unverified.
No disc images, saves or emulator states are included.
"""

if __name__=='__main__':
    folder,output=map(Path,sys.argv[1:])
    package(folder,output,name_prefix=NAME,readme=README,checker='verify_r17.py',hashes=DISCS)
