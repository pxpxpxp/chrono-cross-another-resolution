"""Measure menu text in the December 2 .888 patches, in renderer coordinates."""
import argparse
from pathlib import Path
import struct

from party_spacing import parse, projection, raw_offset, require
from status_spacing import DESCRIPTORS, MAIN_SIZE, ink_reader, read_resources

HELPER_BASE = 0x8018e208
FRAME_NAMES = 0x5c34


def cstring(module, offset):
    require(0 <= offset < len(module), "String pointer outside module")
    end = module.index(b"\0", offset, min(offset + 161, len(module)))
    text = module[offset:end].decode("ascii")
    require(text and text.isprintable(), "Unexpected menu string")
    return text


def check_words(module, address, expected):
    actual = struct.unpack_from(f"<{len(expected)}I", module, address - HELPER_BASE)
    require(actual == expected, f"Unexpected .888 instructions at {address:#x}")


def inspect(main, helper):
    # The guarded mode-6 override compares the entire string including its NUL.
    check_words(helper, 0x80192424, (0x268dff79, 0x398c0006, 0x15800017, 0x2dad0010))
    check_words(helper, 0x80192438, (0x266dff61, 0x2dad0013, 0x11a00012,
                                     0x3c0c8019, 0x258c2640))
    check_words(helper, 0x8019246c, (0x24140095, 0x26730001, 0x241700c4, 0x241e0001,
                                     0x03c02825, 0x24120008, 0x080644e6, 0x02403025))
    prompt = cstring(helper, 0x4438)
    require(prompt == "PLEASE SELECT A BLOCK...", "Unexpected memory-card prompt")
    measure = [ink_reader(helper, role, 8) for role in (0, 1)]
    low, high = measure[1](prompt)
    advance = sum(helper[DESCRIPTORS + 4 * (95 + ord(ch) - 32) + 3] for ch in prompt)
    require((low, high, advance) == (0, 155, 156), "Unexpected prompt ink or advance")
    print(f"Memory-card prompt: x=[{149+low},{149+high}), advance={advance}, "
          f"remaining ink budget={196-high}; y=input y+1.")

    # The matching routine loads one pointer from the table and returns a 136px budget.
    check_words(helper, 0x80193da8, (0x3c0e8019, 0x25ce3e3c, 0x0019c880,
                                     0x01d97021, 0x8dce0000))
    check_words(helper, 0x80193df0, (0x240fffff, 0x08064238, 0x24020088))
    check_words(helper, 0x80193c68, (0x2f2e000f,))
    pointers = struct.unpack_from("<15I", helper, FRAME_NAMES)
    names = [cstring(helper, ptr - HELPER_BASE) for ptr in pointers]
    require(len(set(names)) == 15 and all(s.startswith('"') and s.endswith('"') for s in names),
            "Unexpected frame-name table")
    print("Customize frame choices: compact ink widths at 8/8, by font role")
    for name in names:
        print(name, *(read(name)[1] - read(name)[0] for read in measure))
    for role, read in enumerate(measure):
        too_wide = [s for s in names if read(s)[1] > 136]
        require(too_wide == ([] if role == 0 else ['"Our Favorite Martian"']),
                "Unexpected choices exceeding the matched 136px budget")
    widest = '"Our Favorite Martian"'
    reduced = ink_reader(helper, 1, 7)(widest)
    require(reduced == (0, 121), "Unexpected reduced frame-name width")
    print("Widest choice, role 1 at 7/8:", reduced)
    # The mode-5 entry at 0x80190794 starts at 10/8 and sets role 1 before
    # the table matcher. A matched row returns 136 and uses a one-pixel
    # advance allowance. At 0x80190930 the loop decrements scale until it fits.
    check_words(helper, 0x80190794, (0x24010007, 0x02e10826, 0x2c210001, 0x14200002,
                                     0x24160008, 0x2416000a, 0x24010005, 0x16e10012))
    check_words(helper, 0x801907d0, (0x24170001, 0x24020005, 0x14220028, 0x24030000,
                                     0x08064f0c, 0))
    check_words(helper, 0x8019091c, (0x249e0001, 0x02a02025, 0x02e02825, 0x0c0644e6,
                                     0x02c03025, 0x03c2082b, 0x10200006, 0, 0x26c1ffff,
                                     0x2ac20008, 0x1040fff6, 0x0020b025))
    check_words(helper, 0x80191430, (0x00660018, 0x00000812, 0x03e00008, 0x000110c2))
    counts = [0] * 11
    for name in names:
        advance = sum(helper[DESCRIPTORS + 4 * (95 + ord(ch) - 32) + 3] for ch in name)
        scale = next(s for s in range(10, 6, -1) if advance * s // 8 <= 137)
        left, right = ink_reader(helper, 1, scale)(name)
        require(0 <= left < right <= 136, "Scaled frame name outside its ink budget")
        counts[scale] += 1
        print(f"Matched row {name}: {scale}/8, ink {right-left} px")
    require(counts[7:] == [1, 0, 3, 11], "Unexpected Customize scale distribution")

    print("Title and prompt fragments: compact ink widths at 8/8, by font role")
    for off in (0x3a0c, 0x3a59, 0x3a67, 0x3a75, 0x3a8e, 0x3a9a,
                0x3aa5, 0x3aaf, 0x3ac1, 0x3b3b, 0x3b46, 0x3b63):
        title = cstring(main, off)
        print(title, *(read(title)[1] - read(title)[0] for read in measure))


def modules(path, disc):
    helper = read_resources(path, disc)  # Pins patch SHA-256 and verifies all five helper copies.
    patch = path.read_bytes()
    read = projection(patch, parse(patch)[3])
    main = bytes(read(raw_offset(263, i)) for i in range(MAIN_SIZE))
    return main, helper


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    args = cli.parse_args()
    first = modules(args.disc1, 1)
    require(first == modules(args.disc2, 2), "US discs disagree on menu modules")
    inspect(*first)
