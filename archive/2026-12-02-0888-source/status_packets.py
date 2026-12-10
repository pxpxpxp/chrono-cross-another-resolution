"""Read an immutable .888 Status RAM capture and plan stat-row placements."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import struct

from party_spacing import require
from status_spacing import LABELS, LABEL_UV, LABEL_X, ink_reader, layout, read_resources

RAM_BASE = 0x80000000
MAIN_RAM = 0x200000
STATUS_MODE = 0x18e000
DRAW_BUFFER = 0x1f405c
BUFFERS = (0x80072f18, 0x8007ee88)
STATUS_ROOT_OFFSET = 0x86c
LABEL_WIDTHS = (26, 28, 29, 26, 23, 39)
DIGIT_UV = (0x1406, 0x140e, 0x1416, 0x141f, 0x1427, 0x142f, 0x1438, 0x1440, 0x1448, 0x1450)
RIGHT_SLOTS = (90, 146, 202)


@dataclass(frozen=True)
class Draw:
    address: int
    x: int
    y: int
    width: int
    height: int
    uv: int
    palette: int
    page: int
    rgb: int
    epoch: int


def read_rows(ram):
    require(len(ram) in (MAIN_RAM, 4 * MAIN_RAM), "Expected raw 2 or 8 MiB PS1 RAM")

    def u32(offset):
        return struct.unpack_from("<I", ram, offset)[0]

    require(u32(STATUS_MODE) == 1, "Capture is outside the Status renderer")
    buffer = u32(DRAW_BUFFER)
    require(buffer in BUFFERS, "Unexpected .888 Status draw buffer")
    root = buffer + STATUS_ROOT_OFFSET
    offset = root - RAM_BASE
    page = epoch = 0
    visited = set()
    rows = []
    for _ in range(4096):
        require(0 <= offset <= MAIN_RAM - 4 and offset % 4 == 0 and offset not in visited,
                "Invalid or cyclic Status ordering table")
        visited.add(offset)
        tag = u32(offset)
        count = tag >> 24
        offset_end = offset + 4 * (count + 1)
        require(offset_end <= MAIN_RAM, "Status packet exceeds base RAM")
        if count:
            words = struct.unpack_from(f"<{count}I", ram, offset + 4)
            op = words[0] >> 24
            if op in (0x2c, 0x2e) and count >= 5:
                page = words[4] >> 16 & 511
            if op == 0xe1:
                page = words[0] & 511
            elif 0xe3 <= op <= 0xe6:
                epoch += 1
            elif op in (0x64, 0x66, 0x2c, 0x2e):
                require(count >= 2, "Truncated draw packet")
                x, y = struct.unpack("<hh", struct.pack("<I", words[1]))
                if y in (89, 105) and 48 <= x <= 210:
                    require(op in (0x64, 0x2c), "Unrecognized translucent stat draw")
                    expected = 4 if op == 0x64 else 9
                    require(count == expected, "Unexpected Status stat draw packet length")
                    if op == 0x64:
                        width, height = struct.unpack("<HH", struct.pack("<I", words[3]))
                    else:
                        x2, y2, x3, y3, x4, y4 = (
                            item for i in (3, 5, 7)
                            for item in struct.unpack("<hh", struct.pack("<I", words[i]))
                        )
                        require(y2 == y and x3 == x and x4 == x2 and y4 == y3,
                                "Nonrectangular Status stat quad")
                        width, height = x2 - x, y3 - y
                    uv, palette = struct.unpack("<HH", struct.pack("<I", words[2]))
                    rows.append(Draw(RAM_BASE + offset + 4, x, y, width, height, uv,
                                     palette, page, words[0] & 0xffffff, epoch))
        if tag & 0x800000:
            return root, rows
        offset = tag & 0xffffff
    raise ValueError("Status ordering table exceeds the traversal limit")


def identify_fields(rows):
    require(len({draw.epoch for draw in rows}) == 1, "Stat rows cross a clip boundary")
    labels = {}
    digits = [{} for _ in LABELS]
    for draw in rows:
        row = 0 if draw.y == 89 else 3
        if draw.palette == 0x1832 and draw.uv in LABEL_UV:
            field = LABEL_UV.index(draw.uv)
            require(row <= field < row + 3 and draw.page == 0x6c and
                    (draw.x, draw.width, draw.height) == (42 + LABEL_X[field],
                                                          LABEL_WIDTHS[field], 10)
                    and field not in labels, "Unexpected or duplicate .888 stat label")
            labels[field] = draw
            continue
        require(draw.page == 0x6d and draw.palette == 0x34f6 and draw.uv in DIGIT_UV,
                "Unrecognized draw in the Status stat rows")
        digit = DIGIT_UV.index(draw.uv)
        width = 6 if digit == 1 else 7 if digit in (0, 6) else 8
        require((draw.width, draw.height) == (width, 10), "Bad Status digit geometry")
        base = draw.x - (digit == 1)
        for column, right in enumerate(RIGHT_SLOTS):
            if base in (right, right - 8, right - 16):
                slot = (right - base) // 8
                group = digits[row + column]
                require(slot not in group, "Duplicate Status value slot")
                group[slot] = (str(digit), draw)
                break
        else:
            raise ValueError("Status value digit sits outside its native slot")
    require(len(labels) == 6, "Incomplete Status labels")
    values = []
    for group in digits:
        require(1 <= len(group) <= 3 and set(group) == set(range(len(group))),
                "Incomplete or discontinuous Status value")
        ordered = [group[slot] for slot in reversed(range(len(group)))]
        require(len({draw.rgb for _, draw in ordered}) == 1, "Status value uses mixed colors")
        values.append(("".join(char for char, _ in ordered),
                       [draw for _, draw in ordered]))
    return labels, values


def plan_capture(ram, font, role, width):
    root, rows = read_rows(ram)
    labels, values = identify_fields(rows)
    measure = ink_reader(font, role, 8)
    positions = layout([measure(name) for name in LABELS],
                       [measure(text) for text, _ in values], width,
                       label_gap=2 if width == 165 else 3)
    require(positions is not None, "Status text does not fit its pane")
    return {
        "ordering_table": hex(root),
        "role": role,
        "pane_width": width,
        "fields": [
            {
                "label": name,
                "label_packet": hex(labels[i].address),
                "label_draw_x": positions[i][0],
                "value": values[i][0],
                "digit_packets": [hex(draw.address) for draw in values[i][1]],
                "value_draw_x": positions[i][1],
                "source_y": labels[i].y,
            }
            for i, name in enumerate(LABELS)
        ],
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc", type=int, choices=(1, 2))
    cli.add_argument("bps", type=Path)
    cli.add_argument("ram", type=Path)
    cli.add_argument("--role", type=int, choices=(0, 1), default=1)
    cli.add_argument("--width", type=int, choices=(165, 188), default=165)
    args = cli.parse_args()
    if not __debug__:
        cli.error("run without -O to retain the BPS parser assertions")
    font = read_resources(args.bps, args.disc)
    print(json.dumps(plan_capture(args.ram.read_bytes(), font, args.role, args.width), indent=2))


if __name__ == "__main__":
    main()
