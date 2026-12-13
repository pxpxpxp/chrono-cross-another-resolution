"""Restore the two US memory-card banners on the pinned R7 pair."""
from pathlib import Path
import sys

from test_ps1_controller_disc import DIGEST as R7
from ps1_controller import graphics, install_records
from ps1_controller import BANK, STEM, require
from hashlib import sha256
from struct import unpack_from

TITLES = ('SAVE DATA TO YOUR MEMORY CARD.', 'LOAD DATA FROM YOUR MEMORY CARD.')


def restore(gfx):
    require(sha256(gfx).hexdigest() == '4c45c8906a28280c10b64c3393d643273244aae7c0e5aa725dcedabe92a74102',
            'Wrong R7 graphics')
    out = bytearray(gfx)
    for idx, title in enumerate(TITLES, 38):
        start, stop = unpack_from('<HH', gfx, BANK+2*idx)
        data = title.encode('ascii')+b'\n\0'
        require(len(data) == stop-start and 2048 <= BANK+start < BANK+stop <= 4096, 'Wrong extent')
        out[BANK+start:BANK+stop] = data
    return bytes(out)


def build(patch, disc):
    require(sha256(patch).hexdigest() == R7[disc], 'Expected R7 for this disc')
    gfx = graphics(patch)
    return install_records(patch, disc, gfx, restore(gfx), slice(2048, 4096), 1057, 1069, 278, 8)


if __name__ == '__main__':
    folder, out = map(Path, sys.argv[1:])
    pair = {d:build((folder/STEM.format(7, d)).read_bytes(), d) for d in (1, 2)}
    out.mkdir(exist_ok=False)
    for d, data in pair.items():
        (out/STEM.format(8, d)).write_bytes(data)
