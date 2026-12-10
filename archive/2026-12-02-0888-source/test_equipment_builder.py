"""Test the Equipment builder with archived assets in generated disc sectors."""

import argparse
import hashlib
from pathlib import Path
import struct
import zlib

from build_equipment_spacing import Sectors, Target, compose, equipment_edits, verify
from equipment_spacing import reposition_rules
from party_spacing import BASE_PATCHES, PAYLOAD, SECTOR_SIZE, decoded_overlay, parse, projection, raw_offset, seal
from rebuild import enc


def patch_for(source, target, commands):
    body = (b"BPS1" + enc(len(source)) + enc(len(target)) + enc(0) + commands +
            struct.pack("<II", zlib.crc32(source), zlib.crc32(target)))
    return body + struct.pack("<I", zlib.crc32(body))


def check_target_copies():
    source = b"abcd"
    expected = b"abcdXcdXcdXcdcdXcd"
    # SourceRead, one literal, overlapping TargetCopy, then a nested copy.
    commands = enc(12) + enc(1) + b"X" + enc(31) + enc(4) + enc(19) + enc(5)
    base = Target(source, patch_for(source, expected, commands))
    assert base.read(0, base.size) == expected
    for edits in ({3: 65}, {7: 90}, {7: 90, 14: 88}, {0: 80, 15: 81}):
        result = Target(source, compose(base, edits))
        verify(base, result, edits)
        for start in range(len(expected)):
            length = len(expected) - start
            assert result.read(start, length) == result.read(0, len(expected))[start:]


def fixture(patch, disc):
    assert hashlib.sha256(patch).hexdigest() == BASE_PATCHES[disc]
    _, _, _, commands = parse(patch)
    read = projection(patch, commands)

    def known(lba, offset, length):
        return bytes(read(raw_offset(lba, offset + i)) for i in range(length))

    graphics = known(5113, 0x43c10, 38904)
    packed = known(1229, 0, 9 * PAYLOAD)
    assert decoded_overlay(packed, len(graphics))[0] == graphics
    src = bytearray(5300 * SECTOR_SIZE)
    touched = set()

    def put(lba, offset, data):
        for i, value in enumerate(data):
            position = raw_offset(lba, offset + i)
            touched.add(position // SECTOR_SIZE)
            src[position] = value

    for index, value in ((42, 1068), (6108, 5113), (6186, 46 << 24 | 1230),
                         (6187, 1239), (6190, 46 << 24 | 1240), (6191, 1249)):
        put(24, 4 * index, struct.pack("<I", value))
    put(5113, 32, struct.pack("<II", 0x804c3c10, len(graphics)))
    put(1068, 0, graphics)
    put(5113, 0x43c10, graphics)
    put(1230, 0, packed)
    put(1240, 0, packed)
    for lba in touched:
        start = lba * SECTOR_SIZE
        src[start + 1:start + 11] = b"\xff" * 10
        src[start + 15] = 2
        src[start:start + SECTOR_SIZE] = seal(src[start:start + SECTOR_SIZE])
    return src, graphics


def check_fixture(patch, disc):
    source, graphics = fixture(patch, disc)
    base = Target(source, patch_for(source, source, enc((len(source) - 1) * 4)))
    edits = equipment_edits(base)
    final = Target(source, compose(base, edits))
    verify(base, final, edits)
    sectors = Sectors(final)
    candidate, offsets = reposition_rules(graphics)
    assert len(offsets) == 33
    assert sectors.payload(1068, 0, len(graphics)) == candidate
    assert sectors.payload(5113, 0x43c10, len(graphics)) == candidate
    for index, lba in ((6186, 1230), (6190, 1240)):
        block = sectors.payload(lba, 0, 9 * PAYLOAD)
        assert decoded_overlay(block, len(graphics), check_in_place=True)[0] == candidate
        assert sectors.payload(24, index * 4 + 3, 1) == bytes([41])
    repaired = {position // SECTOR_SIZE for position in edits}
    for lba in repaired:
        sector = final.read(lba * SECTOR_SIZE, SECTOR_SIZE)
        assert seal(sector) == sector
    print(f"Disc {disc} assets: four edited graphics copies, two catalogue updates and "
          f"{len(repaired)} verified synthetic sectors.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("run without -O to retain test assertions")
    check_target_copies()
    for disc, patch in enumerate((args.disc1, args.disc2), 1):
        check_fixture(patch.read_bytes(), disc)


if __name__ == "__main__":
    main()
