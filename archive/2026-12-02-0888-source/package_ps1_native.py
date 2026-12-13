"""Package the pinned US R16 standalone pair and read-only checker."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r16 import DISCS, TARGET

NAME = 'Chrono_Cross_PS1_Layout_240p_R16'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R16  /  US 240p  /  PRIVATE TEST

Continue, name entry and the party screen during loading now use the
game's textured lettering. The R15 gear headings, original equipment
baselines, green bars, lowercase t fix and fast menu code remain.
Keep R15 as a fallback.

""" + INSTALL.replace('R13','R16').replace('r13','r16') + """Patched BIN SHA-256, Disc 1 then Disc 2
""" + TARGET[1] + '\n' + TARGET[2] + """

Checks and limits
Both standalone patches reproduced and applied to clean US inputs.
PCSX-ReARMed with 2 MiB and an experimental 8 MiB mapping reached
Continue and both missing-card prompts on both discs. Disc 1 reached
name entry, Status, Equipment, Elements Use and Allocate. Six Status
returns to the field and a final menu reopen passed in each RAM mode.
The outgoing Elements screen briefly holds its backdrop during the fade.
Black frame counts matched R15 in four measured transitions. This does
not establish identical load times. Other text routes may remain.
Disc 2 gameplay, swaps, populated cards, MiSTer and original hardware
are unverified. No game images, memory cards or save states included.
"""

if __name__=='__main__':
    folder,output=map(Path,sys.argv[1:])
    package(folder,output,name_prefix=NAME,readme=README,checker='verify_r16.py',hashes=DISCS)
