"""Independent readback, geometry and full generated-source BPS replay for Type 37."""
import argparse
import hashlib
from pathlib import Path
import string
import struct
import zlib

from build_equipment_spacing import Sectors, Target
from build_menu_type import CHECK_LOAD, MAIN_COPIES, FNV_LOAD, fnv, load_t3, stage
from build_party_hp import adjust, resources
from menu_type import edges, fit, index, metrics, search, strings, STRESS
from party_spacing import BASE_PATCHES, PAYLOAD, SECTOR_SIZE, decoded_overlay, seal
from status_spacing import FONT_COPIES, FONT_SIZE, MAIN_SIZE, audit_layout, ink_reader
from status_packets import MAIN_RAM, BUFFERS, plan_capture
from test_party_hp import GeneratedSource, test_code
from test_status_packets import fixture


def check_geometry(main, original, revised):
    # Independent of the trial ranking. Only advance bytes may differ.
    allowed = set()
    for role in (0, 1):
        for ch in string.ascii_letters:
            step, _, high = edges(original, role, ch, 8, 0)
            if step-high == 2 and ch not in "Il":
                allowed.add(index(role, ch)+3)
        for scale in range(8, 18):
            for phase in range(8):
                for ch in string.ascii_letters:
                    step, _, high = edges(revised, role, ch, scale, phase)
                    assert (phase+step)*scale//8 - high >= 1
        for width, gap in ((165, 2), (188, 3)):
            worst, n = audit_layout(revised, role, 8, width, gap)
            assert n == 6000 and worst <= width
            for size in (MAIN_RAM, 4*MAIN_RAM):
                for buffer in BUFFERS:
                    plan = plan_capture(fixture(size, buffer), revised, role, width)
                    assert [f["source_y"] for f in plan["fields"]] == [89]*3+[105]*3
                    for kind in ("missing digit", "mixed color", "cycle", "old anchor"):
                        try:
                            plan_capture(fixture(size, buffer, kind), revised, role, width)
                        except ValueError:
                            continue
                        raise AssertionError(kind)
    assert len(allowed) == 26
    assert {i for i, (a, b) in enumerate(zip(original, revised)) if a != b} == allowed
    assert all(revised[i] == original[i]-1 for i in allowed)
    rows, names = strings(main, original)
    for role in (0, 1):
        for s in range(7, 11):
            read = ink_reader(revised, role, s)
            for k, row in rows.items():
                for text in row+STRESS[k]+(names if k == "Customize" else []):
                    assert metrics(revised, role, text, s)[0] == read(text)[1]
    for name in names:
        scale = fit(revised, name)
        right, gaps = metrics(revised, 1, name, scale)
        assert scale >= 8 and right <= 136 and min(gaps) >= 1
    assert search(main, original)[0] == revised
    print("26 advances, 8,320 letter/scale/phase checks, 15 frame names, "
          "24,000 host Status cases, 16 valid and 64 invalid synthetic packets passed")


def replay(a, b):
    crc_a = crc_b = differences = 0
    changed = set()
    assert a.header == b.header and a.patch[-12:-8] == b.patch[-12:-8]
    for p in range(0, a.size, SECTOR_SIZE*256):
        n = min(a.size-p, SECTOR_SIZE*256)
        old, new = a.read(p, n), b.read(p, n)
        crc_a, crc_b = zlib.crc32(old, crc_a), zlib.crc32(new, crc_b)
        if old == new:
            continue
        for j in range(0, n, SECTOR_SIZE):
            x, y = old[j:j+SECTOR_SIZE], new[j:j+SECTOR_SIZE]
            if x != y:
                assert x[:24] == y[:24] and seal(x) == x and seal(y) == y
                differences += sum(u != v for u, v in zip(x, y))
                changed.add((p+j)//SECTOR_SIZE)
    assert crc_a ^ crc_b == (int.from_bytes(a.patch[-8:-4], "little") ^
                             int.from_bytes(b.patch[-8:-4], "little"))
    print(f"Full synthetic replay, CRC delta, {len(changed)} sectors, {differences} bytes")
    return changed


def check(path, output, disc, version=37):
    patch = path.read_bytes()
    assert hashlib.sha256(patch).hexdigest() == BASE_PATCHES[disc]
    partial, code, graphics = resources(patch)
    if version in (122,123,124,125,126,127,128):
        from section_fit import recover
        recover(partial, graphics)
    source = GeneratedSource(partial.source)
    candidate = (output / f"Chrono_Cross_0888_Type{version}_Disc{disc}.bps").read_bytes()
    print(f"Disc {disc}", hashlib.sha256(candidate).hexdigest(), flush=True)
    base, final = Target(source, patch), Target(source, candidate)
    changed = replay(base, final)
    a, b = Sectors(base), Sectors(final)
    original, font = [s.payload(279, 0, FONT_SIZE) for s in (a, b)]
    oldmain, main = [s.payload(263, 0, MAIN_SIZE) for s in (a, b)]
    expected_main = oldmain[:FNV_LOAD]+load_t3(fnv(font))+oldmain[FNV_LOAD+8:]
    if version in (121,122,123,124,125,126,127,128):
        from row_fit import row_main
        expected_main = row_main(expected_main)
    if version in (126,127,128):
        from description_origins import percent
        expected_main = percent(expected_main)
    if version == 128:
        from recovery_fit import fit_main
        expected_main = fit_main(expected_main)
    assert main == expected_main
    assert b.payload(5113, 112, 8) == struct.pack("<II", sum(main), fnv(font))
    allowed = {36, 948, 5129, 1007, 5188, 1074, 5113, 5113+(0x43c10+0x3514)//PAYLOAD}
    for copies, data in ((MAIN_COPIES, main), (FONT_COPIES, font)):
        for lba, offset in copies:
            assert b.payload(lba, offset, len(data)) == data
            allowed.update(range(lba, lba+(offset+len(data)+PAYLOAD-1)//PAYLOAD))
    revised, sprites = adjust(code, graphics)
    if version in (122,123,124,125,126,127,128):
        sprites = bytearray(sprites)
        for pos in (0x3de4, 0x4014, 0x47e0):
            sprites[pos] = 35
            for lba, offset in ((1068,0),(5113,0x43c10)):
                allowed.add(lba+(offset+pos)//PAYLOAD)
        if version in (123,124,125,126,127,128):
            sprites[0x3de6] = 0xfc
        sprites = bytes(sprites)
        for lba, offset in ((1068,0),(5113,0x43c10)):
            assert b.payload(lba,offset+7*PAYLOAD,2*PAYLOAD) == sprites[7*PAYLOAD:9*PAYLOAD]
    if version in (126,127,128):
        revised = bytearray(revised)
        for pos,old,new in ((0x14828,356,364),(0x1484c,372,388)):
            assert struct.unpack_from('<I', revised, pos)[0]==0x24060000+old
            struct.pack_into('<I', revised, pos, 0x24060000+new)
        revised = bytes(revised)
        if version in (127,128):
            from description_origins import item_title
            revised = item_title(revised)
            print("Checking centered Items heading in all overlay copies")
        for lba in (980,5161):
            allowed.add(lba)
            assert b.payload(lba,0,PAYLOAD)==revised[41*PAYLOAD:42*PAYLOAD]
        print("Type 126 direct and expanded Equipment origins verified")
    revised = revised[:CHECK_LOAD]+load_t3(sum(main))+revised[CHECK_LOAD+8:]
    for lba in (1007, 5188):
        assert b.payload(lba, 1636, 8) == load_t3(sum(main))
    for lba in (948, 5129):
        assert b.payload(lba, 0, PAYLOAD) == revised[9*PAYLOAD:10*PAYLOAD]
    for lba, start in ((1068, 0), (5113, 0x43c10)):
        assert b.payload(lba, start+6*PAYLOAD, PAYLOAD) == sprites[6*PAYLOAD:7*PAYLOAD]
    for i in (6184, 6185, 6186, 6188, 6189, 6190):
        entry, following = struct.unpack("<II", b.payload(24, 4*i, 8))
        first, last = entry & 0x7fffff, following & 0x7fffff
        assert first == int.from_bytes(a.payload(24, 4*i, 4), "little") & 0x7fffff
        allowed.update(range(first, last))
        if i in (6185, 6189):
            assert stage(a, i, oldmain+original) == stage(b, i, main+font)
            continue
        head = 4096 if i in (6184, 6188) else 0
        expected = revised if head else sprites
        assert a.payload(first, 0, head) == b.payload(first, 0, head)
        data = b.payload(first, head, (last-first)*PAYLOAD-head)
        used = (int.from_bytes(data[:4], "little")+7) & ~7
        assert len(data)-used == (entry >> 24)*8 and not any(data[used:])
        assert decoded_overlay(data, len(expected), True)[0] == expected
    assert changed <= allowed
    if version == 37:
        check_geometry(main, original, font)
    elif version in (123,124,125,126,127,128):
        from row_fit import candidate as rows_font
        from equipped import lift
        expected = lift(rows_font(oldmain,original))
        if version in (124,125,126,127,128):
            from controller_fit import fixed
            expected = fixed(oldmain,expected)
            print("Type 124 Controller selector verified")
        if version == 125:
            from description_fit import space_lines
            expected = space_lines(expected)
            print("Type 125 description selector verified")
        if version in (126,127,128):
            expected = bytearray(expected)
            expected[0x49e3] = 0x65
            expected[0x49d7] = 0xba
        if version == 128:
            from recovery_fit import fit_font
            expected = fit_font(expected)
        assert font == expected
        print("Equipped-name guard and Type 123 graphics verified")
    elif version == 122:
        from row_fit import candidate as rows_font
        assert font == rows_font(oldmain,original)
        print("Type 121 main and helper retained. Both direct graphics copies and staged overlays passed.")
    elif version == 121:
        from test_rows import verify_rows
        verify_rows(path, disc, oldmain, original, main, font, code, graphics)
    elif version == 112:
        from test_optical import verify
        verify(oldmain, original, font, code, graphics)
    elif version == 56:
        from test_alphabet import check_alphabet
        check_alphabet(oldmain, original, font, code, graphics)
    else:
        raise ValueError("Unsupported type test")
    test_code(code, revised)
    return main, font, revised, sprites


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc1", type=Path)
    parser.add_argument("disc2", type=Path)
    parser.add_argument("output", type=Path)
    style = parser.add_mutually_exclusive_group()
    style.add_argument("--items", action="store_true", help="Type 127 Items heading")
    style.add_argument("--recovery", action="store_true", help="Type 128 Equipment recovery values")
    style.add_argument("--origins", action="store_true", help="Type 126 Equipment overlay row positions")
    style.add_argument("--descriptions", action="store_true", help="Type 125 Equipment description rows")
    style.add_argument("--controller", action="store_true", help="Type 124 Controller widths")
    style.add_argument("--equipped", action="store_true", help="Type 123 equipped names")
    style.add_argument("--sections", action="store_true", help="Type 122 Equipment headings")
    style.add_argument("--rows", action="store_true", help="Type 121 Controller and Equipment")
    style.add_argument("--optical", action="store_true")
    style.add_argument("--alphabet", action="store_true")
    args = parser.parse_args()
    version = 128 if args.recovery else 127 if args.items else 126 if args.origins else 125 if args.descriptions else 124 if args.controller else 123 if args.equipped else 122 if args.sections else 121 if args.rows else 112 if args.optical else 56 if args.alphabet else 37
    if not __debug__:
        parser.error("Tests require assertions")
    first = check(args.disc1, args.output, 1, version)
    assert check(args.disc2, args.output, 2, version) == first
    print("Both discs agree. No runtime test.")
