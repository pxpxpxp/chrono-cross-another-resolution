"""Compose a private .888 tracking experiment with the layout-0 Main HP edits."""
import argparse
import ctypes
from ctypes.util import find_library
from hashlib import sha256
from pathlib import Path
import struct

from build_equipment_spacing import Sectors, Target, compose
from build_party_hp import adjust, resources, update, verify_mapping
from menu_type import search
from party_spacing import BASE_PATCHES, PAYLOAD, SOURCE_CRC, require
from status_spacing import FONT_COPIES, FONT_SIZE, MAIN_SIZE

MAIN_COPIES = ((263, 0), (1116, 0), (5267, 1032))
CHECK_LOAD = 0x22664
FNV_LOAD = 0x37b0


def fnv(data):
    value = 2166136261
    for byte in data:
        value = ((value ^ byte) * 16777619) & 0xffffffff
    return value


def load_t3(value):
    return struct.pack("<II", 0x3c0b0000 | (value >> 16), 0x356b0000 | (value & 65535))


def block(data, compress):
    lib = ctypes.CDLL(find_library("lz4"))
    fn = lib.LZ4_compress_HC if compress else lib.LZ4_decompress_safe
    fn.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    args = []
    if compress:
        fn.argtypes += [ctypes.c_int]
        args.append(12)
    size = MAIN_SIZE + FONT_SIZE + (512 if compress else 0)
    buffer = ctypes.create_string_buffer(size)
    count = fn(data, buffer, len(data), size, *args)
    require(count > 0 and (compress or count == size), "Invalid staged module block")
    return buffer.raw[:count]


def stage(sectors, index, original, replacement=None):
    record, following = struct.unpack("<II", sectors.payload(24, 4*index, 8))
    start = record & 0x7fffff
    budget = ((following & 0x7fffff) - start)*PAYLOAD
    raw = sectors.payload(start, 0, budget)
    pos = (int.from_bytes(raw[:4], "little") + 7) & ~7
    length, = struct.unpack_from("<I", raw, pos)
    end = pos + 4 + length
    require(budget - ((end+7) & ~7) == (record >> 24)*8 and not any(raw[end:]),
            "Bad staged text padding")
    require(block(raw[pos+4:end], False) == original, "Staged menu modules disagree")
    if replacement is None:
        return raw[:pos]
    packed = block(replacement, True)
    require(block(packed, False) == replacement, "Text module round trip failed")
    revised = raw[:pos] + struct.pack("<I", len(packed)) + packed
    free = (budget-len(revised))//8
    require(0 <= free <= 255, "Text modules exceed stage")
    sectors.payload(start, 0, budget, revised.ljust(budget, b"\0"))
    sectors.payload(24, 4*index+3, 1, bytes([free]))


def replace(data, pos, old, new):
    require(len(old) == len(new) and data[pos:pos+len(old)] == old, "Wrong checksum load")
    return data[:pos]+new+data[pos+len(new):]


def prepare(base, code, graphics, alphabet=False, optical=False, rows=False, headings=False, equipped=False, controller=False, descriptions=False, origins=False, items=False, recovery=False):
    items = items or recovery
    origins = origins or items
    controller = controller or descriptions or origins
    require(not (origins and descriptions), "Choose one description layout")
    equipped = equipped or controller
    headings = headings or equipped
    sectors = Sectors(base)
    main = sectors.payload(263, 0, MAIN_SIZE)
    font = sectors.payload(279, 0, FONT_SIZE)
    chosen, report = search(main, font)
    require(report["selected"] == 37 and fnv(font) == 0x96dbee3d and sum(main) == 0xce8af,
            "Unexpected trial or module")
    if rows or headings:
        from row_fit import candidate, row_main
        chosen = candidate(main, font)
    elif optical:
        from optical import candidate
        chosen = candidate(main, font, 112)
    elif alphabet:
        from compact_type import candidate
        chosen = candidate(main, font, 56)
    if equipped:
        from equipped import lift
        chosen = lift(chosen)
    if controller:
        from controller_fit import fixed
        chosen = fixed(main, chosen)
    if origins:
        from description_origins import small_gaps
        chosen = small_gaps(chosen)
    if descriptions:
        from description_fit import space_lines
        chosen = space_lines(chosen)
    if recovery:
        from recovery_fit import fit_font, fit_main
        chosen = fit_font(chosen)
    revised_main = replace(main, FNV_LOAD, load_t3(fnv(font)), load_t3(fnv(chosen)))
    if rows or headings:
        revised_main = row_main(revised_main)
    revised, sprites = adjust(code, graphics)
    if headings:
        from section_fit import recover, sections
        recover(base, graphics)
        sprites = sections(sprites, sectors)
    if equipped:
        from equipped import weapon_heading
        sprites = weapon_heading(sprites, sectors)
    if origins:
        from description_origins import origins as place_rows, percent
        revised_main = percent(revised_main)
        revised = place_rows(revised, sectors, items)
    if recovery:
        revised_main = fit_main(revised_main)
    before, after = load_t3(sum(main)), load_t3(sum(revised_main))
    revised = replace(revised, CHECK_LOAD, before, after)
    for copies, old, new in ((MAIN_COPIES, main, revised_main), (FONT_COPIES, font, chosen)):
        for lba, pos in copies:
            require(sectors.payload(lba, pos, len(old), new) == old, "Unexpected module copy")
    for lba in (1007, 5188):
        require(sectors.payload(lba, 1636, 8, after) == before, "Unexpected menu sum")
    require(sectors.payload(5113, 112, 8, struct.pack("<II", sum(revised_main), fnv(chosen)))
            == struct.pack("<II", sum(main), fnv(font)), "Wrong cache checksums")
    for index in (6185, 6189):
        stage(sectors, index, main+font, revised_main+chosen)
    return update(base, code, graphics, revised, sprites, sectors=sectors)


def build(path, disc, alphabet=False, optical=False, rows=False, headings=False, equipped=False, controller=False, descriptions=False, origins=False, items=False, recovery=False):
    patch = path.read_bytes()
    require(sha256(patch).hexdigest() == BASE_PATCHES[disc], "Wrong December 2 BPS")
    base, code, graphics = resources(patch)
    edits = prepare(base, code, graphics, alphabet, optical, rows, headings, equipped, controller, descriptions, origins, items, recovery)
    candidate = Target(base.source, compose(base, edits))
    verify_mapping(base, candidate, edits)
    require(int.from_bytes(candidate.patch[-12:-8], "little") == SOURCE_CRC[disc],
            "Unexpected US disc CRC")
    print(disc, sha256(candidate.patch).hexdigest(), len(edits), "bytes", flush=True)
    return candidate.patch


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
    style.add_argument("--optical", action="store_true", help="Build the pass 112 optical test")
    style.add_argument("--alphabet", action="store_true", help="Build the pass 56 alphabet test")
    args = parser.parse_args()
    if not __debug__ or args.output.exists():
        parser.error("Use regular Python and a new output directory")
    pair = [build(args.disc1, 1, args.alphabet, args.optical, args.rows, args.sections, args.equipped, args.controller, args.descriptions, args.origins, args.items, args.recovery), build(args.disc2, 2, args.alphabet, args.optical, args.rows, args.sections, args.equipped, args.controller, args.descriptions, args.origins, args.items, args.recovery)]
    version = 128 if args.recovery else 127 if args.items else 126 if args.origins else 125 if args.descriptions else 124 if args.controller else 123 if args.equipped else 122 if args.sections else 121 if args.rows else 112 if args.optical else 56 if args.alphabet else 37
    args.output.mkdir()
    for disc, data in enumerate(pair, 1):
        (args.output / f"Chrono_Cross_0888_Type{version}_Disc{disc}.bps").write_bytes(data)
