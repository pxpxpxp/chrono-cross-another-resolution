"""Pack only the two verified R13 patches, playlist, cues and local checker."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from verify_r13 import DISCS

NAME = 'Chrono_Cross_PS1_Layout_240p_R13'
README = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R13  /  US 240p  /  PRIVATE TEST

Status now places the equipped names two rows higher, like Equipment.
The underline clears the lowercase y in Mythril and the g tails in Dagger.
The miniature green bars above INNATE have their color back. R13 keeps
the R12 font, lowercase t correction and Elements badge.

Installation
Keep your original US single-track MODE2/2352 BINs, earlier builds and
memory card backups. Use an in-game save, never another version's state.
Extract the ZIP. From the extracted folder check both clean files in order.

python3 verify_r13.py "Disc 1.bin" "Disc 2.bin"

This read-only check verifies the clean US inputs, sectors 934, 935 and
953, both BPS hashes and the full output CRCs. If any check fails, stop.
Use a BPS patcher with verification on. Apply each BPS directly to its
matching CLEAN US disc. Do not stack patches. Name the two outputs

Chrono_Cross_PS1_Layout_240p_R13_Disc1.bin
Chrono_Cross_PS1_Layout_240p_R13_Disc2.bin

Keep both outputs with the supplied CUE files. Load the M3U where
supported. Otherwise open the appropriate CUE and swap discs as usual.

Patched BIN SHA-256, Disc 1 then Disc 2
17f1113a5d7fb4abeb992b7e6911da4148eb1ad418f34886e656072799189b99
2ba683f105bdfde544305522a1591f3a74e68eaed8a8dc339c14ede197ae860b

Checks and limits
Both discs rebuilt and replayed on the host. PCSX-ReARMed in 2 MB mode
reached 75 paired Disc 1 menu views and passed six repeated returns from
Status to the field. Disc 2 reached Continue and card details only.
Disc swap, 8 MB, physical hardware and load timing remain unverified.
Keep R12 and R4 as fallbacks. No game image or save is included.
"""


def package(folder, output, *, name_prefix=NAME, readme=README, checker='verify_r13.py', hashes=DISCS):
    files = {'README.txt': readme.encode('ascii'),
             checker: Path(__file__).with_name(checker).read_bytes()}
    cues = []
    for disc in (1, 2):
        base = f'{name_prefix}_Disc{disc}'
        patch = (folder / (base + '.bps')).read_bytes()
        if sha256(patch).hexdigest() != hashes[disc][1]:
            raise ValueError(f'Unexpected {name_prefix} patch for Disc {disc}')
        files[base + '.bps'] = patch
        cues.append(base + '.cue')
        files[cues[-1]] = (f'FILE "{base}.bin" BINARY\r\n'
                           '  TRACK 01 MODE2/2352\r\n'
                           '    INDEX 01 00:00:00\r\n').encode('ascii')
    files[name_prefix + '.m3u'] = ''.join(cue + '\r\n' for cue in cues).encode('ascii')
    files['SHA256SUMS.txt'] = ''.join(
        f'{sha256(files[name]).hexdigest()}  {name}\n' for name in sorted(files)
    ).encode('ascii')
    with ZipFile(output, 'x') as z:
        for name in sorted(files):
            entry = ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, files[name], compress_type=ZIP_DEFLATED, compresslevel=9)
    print(sha256(output.read_bytes()).hexdigest(), output.name)


if __name__ == '__main__':
    source, target = map(Path, sys.argv[1:])
    package(source, target)
