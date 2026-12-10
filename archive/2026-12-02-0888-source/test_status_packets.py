"""Exercise the packet planner on generated RAM with the verified .888 fonts."""

import argparse
from pathlib import Path
import struct

import status_packets as status

VALUES = ("1", "18", "998", "39", "0", "111")


def sprite(x, y, width, palette, uv, rgb=0x808080):
    return 0x64000000 | rgb, y << 16 | x, palette << 16 | uv, 10 << 16 | width


def fixture(size, buffer, variant="valid"):
    ram = bytearray(size)
    struct.pack_into("<I", ram, status.STATUS_MODE, 1)
    struct.pack_into("<I", ram, status.DRAW_BUFFER, buffer)
    root = buffer - status.RAM_BASE + status.STATUS_ROOT_OFFSET
    packets = []
    for field, text in enumerate(VALUES):
        y = 89 if field < 3 else 105
        label_x = 42 + status.LABEL_X[field]
        if field == 5 and variant == "old anchor":
            label_x += 2
        packets.extend(((0xe100006c,), sprite(label_x, y, status.LABEL_WIDTHS[field],
                                               0x1832, status.LABEL_UV[field])))
        packets.append((0xe100006d,))
        for slot, ch in enumerate(reversed(text)):
            if field == 2 and slot == 1 and variant == "missing digit":
                continue
            digit = int(ch)
            x = status.RIGHT_SLOTS[field % 3] - slot * 8 + (digit == 1)
            width = 6 if digit == 1 else 7 if digit in (0, 6) else 8
            rgb = 0x404040 if field == 2 and slot == 1 and variant == "mixed color" else 0x808080
            packets.append(sprite(x, y, width, 0x34f6, status.DIGIT_UV[digit], rgb))
    for index, words in enumerate(packets):
        offset = root + index * 48
        next_offset = offset + 48
        if index == len(packets) - 1:
            next_offset = root if variant == "cycle" else 0xffffff
        struct.pack_into(f"<{len(words) + 1}I", ram, offset,
                         len(words) << 24 | next_offset, *words)
    return ram


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("run without -O to retain test assertions")
    for disc, path in enumerate((args.disc1, args.disc2), 1):
        font = status.read_resources(path, disc)
        for size in (status.MAIN_RAM, 4 * status.MAIN_RAM):
            for buffer in status.BUFFERS:
                ram = fixture(size, buffer)
                for role in (0, 1):
                    for width in (165, 188):
                        report = status.plan_capture(ram, font, role, width)
                        assert [field["value"] for field in report["fields"]] == list(VALUES)
                        assert [field["source_y"] for field in report["fields"]] == [89] * 3 + [105] * 3
                for variant in ("old anchor", "missing digit", "mixed color", "cycle"):
                    try:
                        status.plan_capture(fixture(size, buffer, variant), font, 1, 165)
                    except ValueError:
                        continue
                    raise AssertionError(f"Unexpected acceptance of {variant}")
    print("32 valid plans and 32 malformed fixtures checked with both archived .888 fonts.")


if __name__ == "__main__":
    main()
