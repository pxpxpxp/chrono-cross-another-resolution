"""Build the scoped .888 Main party HP and ACC/AGL experiment from the pinned BPS pair."""
import argparse
from bisect import bisect_left
import hashlib
import mmap
from pathlib import Path
import struct

from audit_hp_spacing import PARTY_SLASH_DX, SLASH, repack
from build_equipment_spacing import CLEAN_SHA256, Sectors, Target, compose, verify
from party_spacing import (
    BASE_PATCHES, PAYLOAD, SECTOR_SIZE, SOURCE_CRC, crc_delta, decoded_overlay,
    parse, projection, raw_offset, require, seal,
)

BASE = 0x801d2800
CODE_SIZE = 145320
GRAPHICS_SIZE = 38904
CALLERS = (0x801d9f48, 0x801dccac, 0x801dead8, 0x801dec68,
           0x801df390, 0x801df56c, 0x801e669c)
# The renderer saves the layout argument at 124(sp). Use saved s4 for
# the shifted X only until the ACC/AGL anchor has been computed.
WORDS = (
    (0x801d7068, 0x00000000, 0x8fb4007c),  # lw s4,124(sp)
    (0x801d7088, 0x00000000, 0x2e940001),  # sltiu s4,s4,1
    (0x801d7110, 0x10400002, 0x14400002),  # skip clamp when STR < 100
    (0x801d7114, 0x24030063, 0x0014a040),  # sll s4,s4,1 in both paths
    (0x801d7118, 0x02601821, 0x24130063),  # STR = 99
    (0x801d711c, 0x00609821, 0x02d4a023),  # subu s4,s6,s4
    (0x801d71b0, 0x26c40024, 0x26840024),  # current HP
    (0x801d71dc, 0x26c40051, 0x26840051),  # max HP
    (0x801d7228, 0x26d40028, 0x2693005d),  # ACC/AGL after STR formatting
    (0x801d722c, 0x02802021, 0x26c40028),  # STR uses original X
    (0x801d7254, 0x26d3005d, 0x26d40028),  # restore RES anchor in s4
)


def adjust(code, graphics):
    callers = tuple(BASE + i for i in range(0, len(code), 4)
                    if code[i:i+4] == struct.pack("<I", 0x0c075be4))
    require(callers == CALLERS, "Unexpected direct calls to party renderer")
    require(struct.unpack_from("<I", code, 0x801d9f1c - BASE)[0] == 0x00003821,
            "Unexpected layout at party loop")
    dispatch = struct.unpack_from("<17I", code, 0x801f20dc - BASE)
    require(dispatch[:4] == (0x801d7484, 0x801d7610, 0x801d78ac, 0x801d7964)
            and dispatch[16] == dispatch[1], "Unexpected layout dispatch")
    # Each draw uses a one-based list ID and a four-byte count followed by 12-byte sprites.
    for pc, list_id, slash in ((0x801d74a0, 7, 0x3514), (0x801d762c, 52, 0x4138),
                               (0x801d78c8, 47, 0x3b60), (0x801d7980, 110, 0x5f18)):
        require(struct.unpack_from("<I", code, pc - BASE)[0] == 0x24070000 | list_id,
                "Unexpected graphic list selection")
        offset = 0x3090 + struct.unpack_from("<H", graphics, 0x309a + 2 * list_id)[0]
        count, = struct.unpack_from("<I", graphics, offset)
        matches = [p for p in range(offset + 4, offset + 4 + count * 12, 12)
                   if graphics[p:p+12] == SLASH]
        require(matches == [slash], "Unexpected slash descriptor")
    revised = bytearray(code)
    for pc, old, new in WORDS:
        require(struct.unpack_from("<I", code, pc - BASE)[0] == old, "Unexpected party code")
        struct.pack_into("<I", revised, pc - BASE, new)
    sprites = bytearray(graphics)
    sprites[0x3514] += PARTY_SLASH_DX
    return bytes(revised), bytes(sprites)


def source_sector(payload, restores):
    # Mode 2 Form 1 parity excludes MSF. Only bytes 16 onward are reconstructed.
    raw = bytearray(SECTOR_SIZE)
    raw[1:11] = b"\xff" * 10
    raw[15] = 2
    raw[16:24] = bytes.fromhex("00000800") * 2
    raw[24:2072] = payload
    for position, old in restores:
        raw[24 + position] = old
    return seal(raw)


class PartialSource:
    """Supply only the two recovered source sectors and dummy Mode 2 headers."""

    def __init__(self, size, code, graphics):
        self.size = size
        # Undo the prior max HP, ACC/AGL and M.RES. coordinate changes.
        self.known = {
            938: source_sector(code[9*PAYLOAD:10*PAYLOAD], [(476, 84), (596, 96)]),
            1062: source_sector(graphics[6*PAYLOAD:7*PAYLOAD], [(1240, 114)]),
        }

    def __len__(self):
        return self.size

    def __getitem__(self, span):
        sector, offset = divmod(span.start, SECTOR_SIZE)
        end = offset + span.stop - span.start
        if end <= 16:
            return self.known[938][offset:end]
        require(sector in self.known and offset >= 16 and end <= SECTOR_SIZE,
                f"Unresolved source bytes at sector {sector}, offsets {offset}..{end}")
        return self.known[sector][offset:end]


def resources(patch):
    size, _, _, ops = parse(patch)
    read = projection(patch, ops)

    def payload(lba, offset, length):
        return bytes(read(raw_offset(lba, offset + i)) for i in range(length))

    start = int.from_bytes(payload(24, 6184 * 4, 4), "little") & 0x7fffff
    code = decoded_overlay(payload(start, 4096, 36 * PAYLOAD))[0]
    graphics = payload(5113, 0x43c10, GRAPHICS_SIZE)
    source = PartialSource(size, code, graphics)
    target = Target(source, patch)
    for sector, block in ((948, code[9*PAYLOAD:10*PAYLOAD]), (5129, code[9*PAYLOAD:10*PAYLOAD]),
                          (1074, graphics[6*PAYLOAD:7*PAYLOAD])):
        # Require all four EDC bytes and independent parity evidence in the pinned BPS.
        check = [read(sector*SECTOR_SIZE + i) for i in range(2072, SECTOR_SIZE)]
        require(None not in check[:4] and sum(x is not None for x in check[4:]) >= 30,
                "Insufficient checksum evidence")
        require(target.read(sector*SECTOR_SIZE + 16, SECTOR_SIZE-16) == source_sector(block, [])[16:],
                f"Sector {sector} failed reconstruction")
    return target, code, graphics


def update(target, code, graphics, revised, sprites, *, sectors=None):
    if sectors is None:
        sectors = Sectors(target)

    def record(index):
        return int.from_bytes(sectors.payload(24, index * 4, 4), "little")

    def stage(index, prefix, before, after):
        start = record(index) & 0x7fffff
        budget = ((record(index+1) & 0x7fffff) - start) * PAYLOAD - prefix
        old = sectors.payload(start, prefix, budget)
        used = (int.from_bytes(old[:4], "little") + 7) & ~7
        require(decoded_overlay(old, len(before))[0] == before and not any(old[used:])
                and budget - used == (record(index) >> 24) * 8, "Unexpected staged data")
        packed = repack(after)
        free = (budget - len(packed)) // 8
        require(0 <= free <= 255 and decoded_overlay(packed, len(after), True)[0] == after,
                "Stage size or in-place verification failed")
        sectors.payload(start, prefix, budget, packed.ljust(budget, b"\0"))
        sectors.payload(24, 4*index + 3, 1, bytes([free]))

    for sector in (948, 5129):
        sectors.payload(sector, 0, PAYLOAD, revised[9*PAYLOAD:10*PAYLOAD])
    for sector, offset in ((1068, 0), (5113, 0x43c10)):
        pos = offset + 0x3514
        require(sectors.payload(sector, pos, 12) == SLASH, "Unexpected direct or cached slash")
        sectors.payload(sector, pos, 1, sprites[0x3514:0x3515])
    for index in (6184, 6188):
        stage(index, 4096, code, revised)
        stage(index + 2, 0, graphics, sprites)
    return dict(sectors.edits())


def verify_mapping(before, after, edits):
    """Prove unedited source mappings and prevent any target-copy alias of a changed byte."""
    require(before.header == after.header and before.size == after.size, "BPS header mismatch")
    positions = sorted(edits)
    require(all(p % SECTOR_SIZE >= 24 for p in edits), "Unexpected sector header change")
    left = right = pos = 0
    while pos < before.size:
        a, n, k, src, *_ = before.commands[left]
        b, m, kind, ref, *_ = after.commands[right]
        stop = min(a+n, b+m)
        src += pos - a
        ref += pos - b
        first = bisect_left(positions, pos)
        last = bisect_left(positions, stop, first)
        if kind in (0, 2):
            require(first == last and k in (0, 2) and ref == src, "Source mapping changed")
        elif kind == 3:
            require(first == last and k == 3 and src == ref and
                    bisect_left(positions, ref) == bisect_left(positions, ref + stop - pos),
                    "Unexpected target alias")
        else:
            original = bytearray(before.read(pos, stop-pos))
            for p in positions[first:last]:
                original[p-pos] = edits[p]
            require(after.patch[ref:ref+stop-pos] == original, "Unexpected literal")
        pos = stop
        left += pos == a+n
        right += pos == b+m
    delta = {p: before.read(p, 1)[0] ^ v for p, v in edits.items()}
    old_crc, = struct.unpack_from("<I", before.patch, len(before.patch)-8)
    require(old_crc ^ crc_delta(before.size, delta) == int.from_bytes(after.patch[-8:-4], "little"),
            "Target CRC delta mismatch")
    for sector in {p // SECTOR_SIZE for p in positions}:
        raw = after.read(sector * SECTOR_SIZE, SECTOR_SIZE)
        require(seal(raw) == raw, "Invalid revised sector")


def build(path, disc, clean=None):
    patch = path.read_bytes()
    require(hashlib.sha256(patch).hexdigest() == BASE_PATCHES[disc], "Wrong .888 base patch")
    base, code, graphics = resources(patch)
    revised, sprites = adjust(code, graphics)
    edits = update(base, code, graphics, revised, sprites)
    candidate = Target(base.source, compose(base, edits))
    require(int.from_bytes(candidate.patch[-12:-8], "little") == SOURCE_CRC[disc], "Source CRC mismatch")
    verify_mapping(base, candidate, edits)
    if clean is not None:
        with clean.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as source:
            require(hashlib.sha256(source).hexdigest() == CLEAN_SHA256[disc], "Wrong clean US BIN")
            for sector, recovered in base.source.known.items():
                begin = sector * SECTOR_SIZE
                require(source[begin+16:begin+SECTOR_SIZE] == recovered[16:],
                        "Clean BIN differs from the reconstructed sector")
            verify(Target(source, patch), Target(source, candidate.patch), edits)
            print(f"Disc {disc}: clean-source replay and target CRCs passed")
    print(f"Disc {disc}: {len(edits)} changed bytes in {len({p // SECTOR_SIZE for p in edits})} sectors")
    print(hashlib.sha256(candidate.patch).hexdigest())
    return candidate.patch


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc1", type=Path)
    parser.add_argument("disc2", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clean", nargs=2, type=Path, metavar=("US1", "US2"),
                        help="Also verify both complete BPS replays against private clean BINs")
    args = parser.parse_args()
    if not __debug__ or args.output.exists():
        parser.error("Use regular Python and a new output directory")
    clean = args.clean or (None, None)
    pair = [build(args.disc1, 1, clean[0]), build(args.disc2, 2, clean[1])]
    args.output.mkdir()
    for disc, data in enumerate(pair, 1):
        (args.output / f"Chrono_Cross_0888_Main_HP_Test_Disc{disc}.bps").write_bytes(data)
