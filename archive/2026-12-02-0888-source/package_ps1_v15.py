"""Promote the verified private R24 pair to v1.5 without changing any BPS bytes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PARENT = 'a3fa959f0972e5268fc6c24858f2d29c454697095a52dbdaa4f9e8df0a6cfe36'
PREVIOUS = 'Chrono_Cross_PS1_Layout_240p_R24_Disc{disc}'
TITLE = 'Chrono Cross - Another Resolution v1.5'
DISC = TITLE + ' (Disc {disc})'
FILENAME = 'Chrono_Cross_Another_Resolution_v1.5.zip'

README = f"""CHRONO CROSS
Another Resolution v1.5
US PlayStation  /  240p menus  /  Both discs

The menus stay in 240p as you move between the field and the menu.
This version refines small numbers, equipment headings, item descriptions
and memory card prompts. It also retains the menu loading improvements.
Both memory configurations use the same two patches.

Installation

1. Back up your memory card. Keep the original single-track US BIN files
   (MODE2/2352) and extract this entire ZIP into a new folder.

2. To check your inputs, run this command from the extracted folder using
   Python 3. Replace the sample paths with your original BIN paths.

   python3 verify.py "Disc 1.bin" "Disc 2.bin"

   The checker verifies both original files, both patches and the expected
   patched outputs in memory. It writes no game files. Stop on any error.

3. Use a BPS patcher with verification enabled. Apply each BPS directly to
   its matching clean disc. Never apply it on top of an earlier patch.
   Save each result in the extracted folder using these exact names.

   {DISC.format(disc=1)}.bin
   {DISC.format(disc=2)}.bin

4. Keep the CUE files beside those outputs. On players with playlist
   support, load the following file.

   {TITLE}.m3u

   Otherwise open the CUE for the disc you want. Use in-game saves
   when changing versions. Old emulator save states may be incompatible.

Test coverage

PCSX-ReARMed reached both memory card slots and empty-card prompts on
both discs in 2 MB and experimental 8 MB modes. Disc 1 passed repeated
returns from Status and Key Items in both modes. Some expanded-memory
loading moves to the opening logos. Very early input can still add a wait.

Disc 2 gameplay, disc swaps, populated cards, MiSTer and original hardware
remain unverified. This private package contains no game images or saves.
"""


def checker(parent):
    # The parent ZIP is pinned before any source is read. Keep the complete
    # streaming verifier, replacing only the filename, version and fallback text.
    code = parent.read('verify_r24.py').decode('ascii')
    code = code.replace(PREVIOUS + '.bps', DISC + '.bps')
    code = code.replace(' Keep R23 as a fallback.', '').replace('R24', 'v1.5')
    if 'R23' in code or DISC + '.bps' not in code:
        raise ValueError('Unexpected verifier template')
    return code.encode('ascii')


def package(source, output):
    if sha256(source.read_bytes()).hexdigest() != PARENT:
        raise ValueError('Expected the verified R24 private two-disc archive')
    with ZipFile(source) as parent:
        files = {'README.txt': README.encode('ascii'), 'verify.py': checker(parent)}
        cues = []
        for d in (1, 2):
            stem = DISC.format(disc=d)
            files[stem + '.bps'] = parent.read(PREVIOUS.format(disc=d) + '.bps')
            cues.append(stem + '.cue')
            files[cues[-1]] = (f'FILE "{stem}.bin" BINARY\r\n'
                               '  TRACK 01 MODE2/2352\r\n'
                               '    INDEX 01 00:00:00\r\n').encode('ascii')
    files[TITLE + '.m3u'] = ''.join(name + '\r\n' for name in cues).encode('ascii')
    files['SHA256SUMS.txt'] = ''.join(
        f'{sha256(files[name]).hexdigest()}  {name}\n' for name in sorted(files)
    ).encode('ascii')
    with ZipFile(output, 'x') as archive:
        for name in sorted(files):
            entry = ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, files[name], compress_type=ZIP_DEFLATED, compresslevel=9)
    print(sha256(output.read_bytes()).hexdigest(), output.name)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('parent_zip', type=Path)
    parser.add_argument('destination', type=Path, help='Existing output directory')
    args = parser.parse_args()
    package(args.parent_zip, args.destination / FILENAME)
