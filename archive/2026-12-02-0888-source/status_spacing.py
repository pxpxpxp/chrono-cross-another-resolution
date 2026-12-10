"""Evaluate the right-edge Status placement with the archived .888 glyphs."""

import argparse
import ctypes
from ctypes.util import find_library
from functools import cache
import hashlib
from pathlib import Path
import struct

from party_spacing import (
    BASE_PATCHES, PAYLOAD, decoded_overlay, parse, projection, raw_offset, require,
)

LABELS = ("STR.", "ACC.", "MAG.", "RES.", "AGL.", "M.RES.")
LABEL_UV = (0x7301, 0x733c, 0x7376, 0x731f, 0x735b, 0x7397)
LABEL_X = (8, 61, 119, 8, 63, 112)
FONT_COPIES = ((279, 0), (1132, 0), (5275, 776))
MAIN_SIZE = 16128
FONT_SIZE = 0x5fc8
DESCRIPTORS = 0x192a4c - 0x18e208
RUNS = 0x192d44 - 0x18e208


def decompress_modules(block):
    start = (int.from_bytes(block[:4], "little") + 7) & ~7
    count, = struct.unpack_from("<I", block, start)
    packed = block[start + 4:start + 4 + count]
    require(count == len(packed), "Truncated staged font module")
    name = find_library("lz4")
    require(name, "System liblz4 is required")
    lz4 = ctypes.CDLL(name)
    decode = lz4.LZ4_decompress_safe
    decode.argtypes = (ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int)
    output = ctypes.create_string_buffer(MAIN_SIZE + FONT_SIZE)
    require(decode(packed, output, count, len(output)) == len(output),
            "Wrong staged executable and font size")
    return output.raw[MAIN_SIZE:]


def read_resources(path, disc):
    patch = path.read_bytes()
    require(hashlib.sha256(patch).hexdigest() == BASE_PATCHES[disc],
            f"Disc {disc} needs the exact December 2 Lighter Pixel Font patch")
    _, _, _, commands = parse(patch)
    read = projection(patch, commands)

    def payload(lba, offset, size):
        data = [read(raw_offset(lba, offset + n)) for n in range(size)]
        require(None not in data, f"Unresolved bytes at sector {lba}")
        return bytes(data)

    def catalog(index):
        return int.from_bytes(payload(24, index * 4, 4), "little") & 0x7fffff

    def stage(index):
        start = catalog(index)
        return payload(start, 0, (catalog(index + 1) - start) * PAYLOAD)

    font = payload(*FONT_COPIES[0], FONT_SIZE)
    require(all(payload(*copy, FONT_SIZE) == font for copy in FONT_COPIES[1:]),
            "Direct and expanded RAM helper copies differ")
    require(all(decompress_modules(stage(i)) == font for i in (6185, 6189)),
            "Staged font does not match the direct helper")

    bank = catalog(6108)
    address, size = struct.unpack("<II", payload(bank, 32, 8))
    require((address, size) == (0x804c3c10, 38904), "Unexpected graphics descriptor")
    graphics = payload(bank, address - 0x80480000, size)
    require(all(decoded_overlay(stage(i), size)[0] == graphics for i in (6186, 6190)),
            "Staged graphics do not match the expanded RAM graphics")

    for field, uv in enumerate(LABEL_UV):
        identity = struct.pack("<HH", uv, 0x1832)
        matches = [struct.unpack_from("<HH", graphics, n - 4)
                   for n in range(4, len(graphics) - 7) if graphics[n:n + 4] == identity]
        require(matches == [(LABEL_X[field], 47 if field < 3 else 63)] * 3,
                f"Unexpected native label coordinates for {LABELS[field]}")
    return font


def ink_reader(font, role, scale):
    """Measure horizontal ink using .888's accumulated pen and eighths scale."""
    require(role in (0, 1) and 7 <= scale <= 17, "Invalid compact font role or scale")

    @cache
    def glyph(char):
        require(32 <= ord(char) <= 126, "Character outside compact font")
        offset = DESCRIPTORS + 4 * (role * 95 + ord(char) - 32)
        first, count, advance = struct.unpack_from("<HBB", font, offset)
        require(advance and (count or char == " ") and first + count <= 626,
                "Invalid compact glyph")
        boxes = []
        for index in range(first, first + count):
            left, right, _, height = struct.unpack_from("<BBBB", font, RUNS + 4 * index)
            require(right > left and 0 < height <= 12, "Invalid compact glyph rectangle")
            boxes.append((left, right))
        return advance, tuple(boxes)

    @cache
    def measure(text):
        pen = 0
        left, right = None, None
        for char in text:
            advance, boxes = glyph(char)
            for low, high in boxes:
                begin = (pen + low) * scale // 8
                end = max(begin + 1, (pen + high) * scale // 8)
                left = begin if left is None else min(left, begin)
                right = end if right is None else max(right, end)
            pen += advance
        require(left is not None, "Text has no visible compact glyphs")
        return left, right

    return measure


def layout(labels, values, width, label_gap=3, column_gap=5, origin=48):
    """Return the six label/value draw origins with shared visible edges."""
    columns = [
        max(labels[i][1] - labels[i][0] + label_gap + values[i][1] - values[i][0]
            for i in (col, col + 3))
        for col in range(3)
    ]
    if sum(columns) + 2 * column_gap > width:
        return None
    starts = (origin, origin + columns[0] + column_gap,
              origin + columns[0] + columns[1] + 2 * column_gap)
    return tuple((starts[i % 3] - labels[i][0],
                  starts[i % 3] + columns[i % 3] - values[i][1])
                 for i in range(6))


def check_layout(labels, extents, result, width, label_gap):
    previous_end = 43
    for col in range(3):
        f, g = col, col + 3
        left = [result[i][0] + labels[i][0] for i in (f, g)]
        right = [result[i][1] + extents[i][1] for i in (f, g)]
        require(left[0] == left[1] and right[0] == right[1],
                "Label or value edges diverged within a column")
        require((col != 0 or left[0] == 48) and
                left[0] - previous_end >= 5 and right[0] <= 48 + width,
                "Column touches a neighbor or exceeds the pane")
        require(all(result[i][1] + extents[i][0] -
                    (result[i][0] + labels[i][1]) >= label_gap for i in (f, g)),
                "Label/value ink gap is too small")
        previous_end = right[0]


def audit_layout(font, role, scale, width, label_gap):
    measure = ink_reader(font, role, scale)
    labels = [measure(label) for label in LABELS]
    numbers = [measure(str(value)) for value in range(1000)]
    worst = max(numbers, key=lambda box: box[1] - box[0])
    # Each column's width is monotone in the width of either value. The
    # widest value in all six fields bounds every mixed combination.
    worst_width = sum(max(labels[i][1] - labels[i][0] for i in (c, c + 3))
                      + label_gap + worst[1] - worst[0] for c in range(3)) + 10
    successful = 0
    values = [worst] * 6
    extremes = layout(labels, values, width, label_gap)
    require((extremes is not None) == (worst_width <= width), "Bad width bound")
    for field in range(6):
        for value in numbers:
            values[field] = value
            result = layout(labels, values, width, label_gap)
            if result is not None:
                check_layout(labels, values, result, width, label_gap)
                successful += 1
        values[field] = worst
    return worst_width, successful


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("run without -O to retain the BPS parser assertions")
    font = read_resources(args.disc1, 1)
    require(read_resources(args.disc2, 2) == font, "Discs contain different compact fonts")
    print("Both discs: five font copies and three staged/cache label lists agree.")
    for role in (0, 1):
        needed, cases = audit_layout(font, role, 8, 165, 3)
        require((needed, cases) == (168, 208), "Three-pixel narrow-pane reference changed")
        for scale in range(7, 18):
            for width, gap in ((165, 2), (188, 3)):
                needed, cases = audit_layout(font, role, scale, width, gap)
                if scale == 8:
                    require(cases == 6000, "Native-scale placement no longer fits")
                print(f"role {role}, scale {scale:2}/8, pane {width}: "
                      f"label gap {gap}, worst width {needed:3}, accepted {cases:4}/6000")


if __name__ == "__main__":
    main()
