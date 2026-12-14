"""Build the private US 1.5 Heading Test archive from the two verified R25 patches."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import package_ps1_v15 as base
import verify_r24 as baseline

TITLE = 'Chrono Cross - Another Resolution 1.5 - Heading Test'
DISC = TITLE + ' (Disc {disc})'
FILENAME = 'Chrono_Cross_1.5_Heading_Test.zip'
SOURCE = 'Chrono_Cross_PS1_Layout_240p_R25_Disc{disc}.bps'
PATCHES = {
    1: '2ded2e91fd057cdc442030e1494969c38a6e0d9cd7992f52b74ec9c5046fa757',
    2: 'e382bf2233998b1dccb97b35a94dbb6e42d2036dd89f479d53d07c314595ece6',
}
TARGETS = {
    1: 'b939e92f8bdbac00ef666b1c9d1d31d105b98a9441fbba8d94c6d4de6d261129',
    2: '4e5ea45f9c80989f6a1c8bf69f63f28507b584dad9454fc072c0695f5ebda9fa',
}

INSTALL = base.README[base.README.index('Installation'):base.README.index('Test coverage')]
README = """CHRONO CROSS
Another Resolution 1.5 - Heading Test
US PlayStation  /  240p menus  /  Both discs

This private build tests new section headings in the 240p menus.
Keep your existing 1.5 files in a separate folder for comparison.
Both 2 MB and experimental 8 MB configurations use the same patches.

""" + INSTALL.replace(base.TITLE, TITLE) + """What to check

Compare these seven headings with your usual 1.5 build.

  Current Party Member
  Member's Condition
  Allocate / Use Elements
  Change Equipment
  Key Items
  Configuration
  MEMORY CARD Operations

Check the letter height, lower strokes and space above each underline.
Look for cropped text near the top edge and any jump when opening or
leaving menus. If you see a problem, note the screen, disc, RAM setting
and device. Keep a backup of your saves.

This package contains no game images or saves.
"""


def checker():
    # Keep the reviewed read-only BPS decoder and clean-disc hashes.
    # Substitute exact names and both sets of expected results.
    code = Path(baseline.__file__).read_text(encoding='ascii')
    changes = [(base.PREVIOUS + '.bps', DISC + '.bps')]
    for d in (1, 2):
        changes.extend([(baseline.DISCS[d][1], PATCHES[d]), (baseline.TARGET[d], TARGETS[d])])
    for old, new in changes:
        if code.count(old) != 1:
            raise ValueError('Unexpected verifier template')
        code = code.replace(old, new)
    code = code.replace(' Keep R23 as a fallback.', '').replace('R24', '1.5 Heading Test')
    if 'R23' in code or DISC + '.bps' not in code:
        raise ValueError('Verifier refers to another build')
    return code.encode('ascii')


def package(source, output):
    files = {'README.txt': README.encode('ascii'), 'verify.py': checker()}
    cues = []
    for d in (1, 2):
        stem = DISC.format(disc=d)
        patch = (source / SOURCE.format(disc=d)).read_bytes()
        if sha256(patch).hexdigest() != PATCHES[d]:
            raise ValueError(f'Unexpected Heading Test patch for Disc {d}')
        files[stem + '.bps'] = patch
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
    parser.add_argument('build', type=Path)
    parser.add_argument('destination', type=Path, help='Existing output directory')
    args = parser.parse_args()
    package(args.build, args.destination / FILENAME)
