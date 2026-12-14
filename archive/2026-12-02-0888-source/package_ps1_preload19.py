"""Package the standalone US R19 private pair with its read-only verifier."""
from pathlib import Path
import sys

from package_ps1_bars import package, README as PREVIOUS
from verify_r19 import DISCS, TARGET

NAME = 'Chrono_Cross_PS1_Layout_240p_R19'
INSTALL = PREVIOUS[PREVIOUS.index('Installation'):PREVIOUS.index('Patched BIN SHA-256')]
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R19  /  US 240p  /  PRIVATE PRELOAD TEST

R19 keeps the R18 menus. On 8 MiB systems it reads the first 736 cache
sectors during the opening logos, leaving 187 for the title. If the end
of the first read is missing, the original full request runs instead.
The 2 MiB path skips the cache. Keep the private R18 pair as a fallback.

""" + INSTALL.replace('R13','R19').replace('r13','r19') + """Patched BIN SHA-256, Disc 1 then Disc 2
""" + TARGET[1] + '\n' + TARGET[2] + """

Timing and verification
PCSX-ReARMed interpreter, HLE, PEOPS. With X at step 1845, Continue
to the slot prompt at 8 MiB fell from 226 to 69 steps on US Disc 1
and from 229 to 69 on Disc 2. Very early input can still wait longer.
Title choices had the same timing as R18 with the tested Start presses.
Opening movie brightness crossed the test threshold 21 and 17 steps
later respectively. Both 2 MiB timing controls were unchanged.

Both discs reached the selector and empty prompts on both memory models.
Disc 1 passed six Status returns and a reopen on each model. These are
emulator observations. Real saves, Disc 2 gameplay, swaps, MiSTer,
original hardware and physical seek times remain unverified.

For a hardware check
Cold boot from the CUE or M3U with your usual settings and a backed-up
card. Check the intro, skip, immediately choose Continue, then confirm
that both slots respond. Check first field menu and repeated returns
from Status and Equipment. Report the disc, RAM, drive or core, and
exact last responsive screen if there is a stall. Revert to the R18
pair if needed. No disc images, saves or emulator states are included.
"""

if __name__=='__main__':
    folder,output=map(Path,sys.argv[1:])
    package(folder,output,name_prefix=NAME,readme=README,checker='verify_r19.py',hashes=DISCS)
