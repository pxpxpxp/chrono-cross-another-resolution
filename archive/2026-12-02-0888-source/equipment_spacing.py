"""Audit a scoped two-line Equipment rule shift against both .888 BPS files."""

import argparse
from collections import Counter
from pathlib import Path
import struct

from audit_hp_spacing import check_repack
from party_spacing import PAYLOAD, decoded_overlay, parse, projection, raw_offset, require
from status_spacing import ink_reader, read_resources

RULE_X = 48
RULE_UV = 0x1255
RULE_PALETTE = 0x34f6
RULE_WIDTH = 128
RULE_HEIGHT = 2
RULE_ROWS = tuple(range(32, 273, 24))
RULE_SHIFT = 4  # Two output scanlines at the menu's 480-to-240 Y transform.
LIST_RANGES = ((0x47c8, 0x4864), (0x4934, 0x49b8), (0x4a94, 0x4b18))
EQUIP_MDEF = ((0x3d68, 127), (0x5e58, 79), (0x5e64, 127))
GRAPHICS_SIZE = 38904


def reposition_rules(graphics):
    adjusted = bytearray(graphics)
    targets = []
    for start, stop in LIST_RANGES:
        rows = []
        for offset in range(start, stop, 12):
            x, y, uv, palette, w, h, page = struct.unpack_from("<hhHHBBH", graphics, offset)
            if (x, uv, palette) != (RULE_X, RULE_UV, RULE_PALETTE):
                continue
            require((w, h, page & 511) == (RULE_WIDTH, RULE_HEIGHT, 13),
                    "Unexpected Equipment rule geometry")
            require(y in RULE_ROWS, "Equipment rule outside the eleven-row grid")
            struct.pack_into("<h", adjusted, offset + 2, y + RULE_SHIFT)
            rows.append(y)
            targets.append(offset + 2)
        require(sorted(rows) == list(RULE_ROWS), "Incomplete Equipment rule set")
    require({i for i, (a, b) in enumerate(zip(graphics, adjusted)) if a != b} == set(targets),
            "Equipment rule update altered unrelated graphics")
    return adjusted, targets


def audit(path, disc):
    font = read_resources(path, disc)
    patch = path.read_bytes()
    _, _, _, commands = parse(patch)
    read = projection(patch, commands)

    def payload(lba, offset, size):
        data = [read(raw_offset(lba, offset + i)) for i in range(size)]
        require(None not in data, "Missing projected Equipment graphics")
        return bytes(data)

    def record(index):
        return int.from_bytes(payload(24, index * 4, 4), "little")

    def catalog(index):
        return record(index) & 0x7fffff

    bank = catalog(6108)
    address, size = struct.unpack("<II", payload(bank, 32, 8))
    require(size == GRAPHICS_SIZE, "Unexpected cached graphics size")
    graphics = payload(bank, address - 0x80480000, size)
    for offset, y in EQUIP_MDEF:
        require(struct.unpack_from("<hhHHBBH", graphics, offset) ==
                (86, y, 0x65a1, 0x1832, 37, 10, 12), "Unexpected M.DEF. anchor")
    revised, targets = reposition_rules(graphics)
    for index in (6186, 6190):
        lba = catalog(index)
        budget = (catalog(index + 1) - lba) * PAYLOAD
        packed = payload(lba, 0, budget)
        original, origins = decoded_overlay(packed, size)
        require(original == graphics, "Staged graphics do not match the cache")
        end, = struct.unpack_from("<I", packed)
        old_free = budget - ((end + 7) & ~7)
        require(old_free == (record(index) >> 24) * 8,
                "Original Equipment catalogue padding does not match its block")
        counts = Counter(origins)
        affected_literals = {origins[offset] for offset in targets}
        shared = max(counts[original_byte] for original_byte in affected_literals)
        aliases = sum(counts[original_byte] for original_byte in affected_literals) - len(targets)
        require(aliases > 0, "Expected Equipment literals to feed unrelated graphics")
        padded = check_repack(packed, revised, budget, size)
        print(f"Disc {disc}, LBA {lba}: 33 rule rows, largest literal alias set {shared}, "
              f"{aliases} aliased bytes outside the rule edits")
        print(f"  catalogue padding in eight-byte units: {old_free // 8} -> {(budget - padded) // 8}")

    low = catalog(42)
    missing = sum(read(raw_offset(low, i)) is None for i in targets)
    print(f"Disc {disc}: {missing}/33 direct rule bytes require the clean source BIN.")
    return font


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    cli.add_argument("--name", action="append", help="Measure an Equipment name at scale 8/8")
    args = cli.parse_args()
    if not __debug__:
        cli.error("run without -O to retain the BPS parser assertions")
    font = audit(args.disc1, 1)
    require(audit(args.disc2, 2) == font, "Discs contain different Equipment fonts")
    for role in (0, 1):
        ink = ink_reader(font, role, 8)
        for label in ("M.DEF.", "MGC.", "Weapons", "Armor", "Accessories",
                      *(args.name or ["Silver Swallow", "Mythril Mail"])):
            left, right = ink(label)
            print(f"role {role}: {label!r} has {right - left} pixels of ink")


if __name__ == "__main__":
    main()
