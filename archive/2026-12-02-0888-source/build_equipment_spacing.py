"""Compose the .888 Equipment test patch against a verified clean US BIN."""

import argparse
from bisect import bisect_left, bisect_right
from contextlib import ExitStack
import hashlib
import mmap
from pathlib import Path
import struct
import zlib

from audit_hp_spacing import repack
from equipment_spacing import GRAPHICS_SIZE, reposition_rules
from party_spacing import (
    BASE_PATCHES, PAYLOAD, SECTOR_SIZE, SOURCE_CRC, crc_delta, decoded_overlay,
    parse, require, seal,
)
from rebuild import enc

CLEAN_SHA256 = {
    1: "01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da",
    2: "e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899",
}


class Target:
    """Read the output of a parsed BPS stream directly from its clean source."""

    def __init__(self, source, patch):
        self.source = source
        self.patch = patch
        self.source_size, self.size, self.header, self.commands = parse(patch)
        require(self.source_size == len(source), "BPS source size mismatch")
        self.starts = [command[0] for command in self.commands]

    def read(self, position, length, depth=0):
        require(0 <= position <= self.size - length and length >= 0 and depth < 200,
                "BPS read outside output or excessive copy depth")
        stop = position + length
        index = bisect_right(self.starts, position) - 1
        result = bytearray()
        while position < stop:
            start, count, kind, ref, *_ = self.commands[index]
            take = min(stop, start + count) - position
            relative = position - start
            if kind == 3:
                period = start - ref
                phase = relative % period
                first = min(take, period - phase)
                result.extend(self.read(ref + phase, first, depth + 1))
                remaining = take - first
                if remaining:
                    pattern = self.read(ref, min(period, remaining), depth + 1)
                    repeats, tail = divmod(remaining, len(pattern))
                    result.extend(pattern * repeats + pattern[:tail])
            else:
                data = self.patch if kind == 1 else self.source
                result.extend(data[ref + relative:ref + relative + take])
            position += take
            index += 1
        return bytes(result)


class Sectors:
    def __init__(self, target):
        self.target = target
        self.edited = {}

    def payload(self, lba, offset, size, replacement=None):
        """Read or replace a payload range across its Mode 2 Form 1 sectors."""
        require(replacement is None or len(replacement) == size, "Wrong replacement size")
        data = bytearray()
        while len(data) < size:
            sector, within = divmod(lba * PAYLOAD + offset + len(data), PAYLOAD)
            n = min(PAYLOAD - within, size - len(data))
            raw = self.edited.get(sector)
            if raw is None:
                raw = self.target.read(sector * SECTOR_SIZE, SECTOR_SIZE)
            begin = 24 + within
            piece = raw[begin:begin + n]
            if replacement is not None:
                updated = replacement[len(data):len(data) + n]
                if updated != piece:
                    if sector not in self.edited:
                        require(seal(raw) == raw, f"Existing sector {sector} fails EDC/ECC")
                        raw = self.edited[sector] = bytearray(raw)
                    raw[begin:begin + n] = updated
            data.extend(piece)
        return bytes(data)

    def edits(self):
        for sector, raw in self.edited.items():
            start = sector * SECTOR_SIZE
            old = self.target.read(start, SECTOR_SIZE)
            for offset, (before, after) in enumerate(zip(old, seal(raw))):
                if before != after:
                    yield start + offset, after


def equipment_edits(target):
    sectors = Sectors(target)

    def record(index):
        return int.from_bytes(sectors.payload(24, index * 4, 4), "little")

    def lba(index):
        return record(index) & 0x7fffff

    direct = lba(42)
    bank = lba(6108)
    pointer, count = struct.unpack("<II", sectors.payload(bank, 32, 8))
    require((bank, pointer, count) == (5113, 0x804c3c10, GRAPHICS_SIZE),
            "Wrong .888 Equipment graphics descriptor")
    bank_offset = pointer - 0x80480000
    graphics = sectors.payload(bank, bank_offset, count)
    require(sectors.payload(direct, 0, count) == graphics,
            "Direct graphics differ from the expanded RAM copy")
    adjusted, _ = reposition_rules(graphics)
    sectors.payload(direct, 0, count, adjusted)
    sectors.payload(bank, bank_offset, count, adjusted)

    packed = repack(adjusted)
    padded_size = (len(packed) + 7) & ~7
    require(decoded_overlay(packed, count, check_in_place=True)[0] == adjusted,
            "Repacked Equipment graphics did not round-trip")
    for index in (6186, 6190):
        start = lba(index)
        budget = (lba(index + 1) - start) * PAYLOAD
        original = sectors.payload(start, 0, budget)
        old_end, = struct.unpack_from("<I", original)
        old_used = (old_end + 7) & ~7
        require(decoded_overlay(original, count)[0] == graphics and
                budget - old_used == (record(index) >> 24) * 8 and
                not any(original[old_used:]), "Unexpected original staged graphics")
        free = budget - padded_size
        require(0 <= free <= PAYLOAD - 8 and free % 8 == 0, "Equipment stage exceeds its sectors")
        sectors.payload(start, 0, budget, packed.ljust(budget, b"\0"))
        sectors.payload(24, index * 4 + 3, 1, bytes([free // 8]))
    return dict(sectors.edits())


def compose(target, edits):
    """Replace selected BPS output bytes while retaining ordinary copy commands."""
    out = bytearray(target.header)
    positions = sorted(edits)
    previous_ref = {2: 0, 3: 0}

    def emit(kind, length, reference=0, literal=b""):
        if length == 0:
            return
        out.extend(enc((length - 1) * 4 + kind))
        if kind == 1:
            out.extend(literal)
        elif kind in previous_ref:
            delta = reference - previous_ref[kind]
            out.extend(enc(abs(delta) * 2 + (delta < 0)))
            previous_ref[kind] = reference + length

    for start, length, kind, ref, *_ in target.commands:
        end = start + length
        begin_key = bisect_left(positions, start)
        local = positions[begin_key:bisect_left(positions, end, begin_key)]
        prior_alias = kind == 3 and (
            bisect_left(positions, ref) < bisect_left(positions, min(start, ref + length))
            or (local and length > start - ref)
        )
        if prior_alias or (local and kind == 1):
            literal = bytearray(target.read(start, length))
            for position in local:
                literal[position - start] = edits[position]
            emit(1, length, literal=literal)
            continue
        if not local:
            emit(kind, length, ref, target.patch[ref:ref + length] if kind == 1 else b"")
            continue
        cursor = start
        index = 0
        while index < len(local):
            position = local[index]
            emit(kind, position - cursor, ref + cursor - start)
            limit = index + 1
            while limit < len(local) and local[limit] == local[limit - 1] + 1:
                limit += 1
            emit(1, limit - index, literal=bytes(edits[q] for q in local[index:limit]))
            cursor = local[limit - 1] + 1
            index = limit
        emit(kind, end - cursor, ref + cursor - start)

    source_crc, target_crc = struct.unpack_from("<II", target.patch, len(target.patch) - 12)
    difference = {position: target.read(position, 1)[0] ^ value for position, value in edits.items()}
    out.extend(struct.pack("<II", source_crc, target_crc ^ crc_delta(target.size, difference)))
    out.extend(struct.pack("<I", zlib.crc32(out)))
    return bytes(out)


def verify(base, revised, edits):
    """Replay every target byte and validate both CRCs without writing a BIN."""
    require((base.size, base.header) == (revised.size, revised.header), "BPS header changed")
    positions = sorted(edits)
    source_crc = zlib.crc32(base.source)
    original_crc = revised_crc = 0
    for offset in range(0, base.size, 1 << 20):
        length = min(1 << 20, base.size - offset)
        original = base.read(offset, length)
        expected = bytearray(original)
        left = bisect_left(positions, offset)
        right = bisect_left(positions, offset + length, left)
        for position in positions[left:right]:
            expected[position - offset] = edits[position]
        actual = revised.read(offset, length)
        require(actual == expected, f"Unexpected target difference in block at {offset}")
        original_crc = zlib.crc32(original, original_crc)
        revised_crc = zlib.crc32(actual, revised_crc)
    for stream, crc in ((base, original_crc), (revised, revised_crc)):
        require(struct.unpack_from("<II", stream.patch, len(stream.patch) - 12) == (source_crc, crc),
                "BPS source or target checksum failed full replay")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc", type=int, choices=(1, 2))
    cli.add_argument("clean", type=Path)
    cli.add_argument("base_bps", type=Path)
    cli.add_argument("output_bps", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("run without -O to retain the BPS parser assertions")
    if args.output_bps.exists():
        cli.error("output BPS must be a new file")
    patch = args.base_bps.read_bytes()
    require(hashlib.sha256(patch).hexdigest() == BASE_PATCHES[args.disc], "Wrong December 2 BPS")
    with ExitStack() as stack:
        clean = stack.enter_context(args.clean.open("rb"))
        source = stack.enter_context(mmap.mmap(clean.fileno(), 0, access=mmap.ACCESS_READ))
        require(hashlib.sha256(source).hexdigest() == CLEAN_SHA256[args.disc], "Wrong clean US BIN")
        require(zlib.crc32(source) == SOURCE_CRC[args.disc], "Wrong clean US BIN CRC")
        base = Target(source, patch)
        edits = equipment_edits(base)
        result = compose(base, edits)
        verify(base, Target(source, result), edits)
        with args.output_bps.open("xb") as stream:
            stream.write(result)
    print(f"Disc {args.disc}: {len(edits)} verified raw byte edits; SHA-256 {hashlib.sha256(result).hexdigest()}")


if __name__ == "__main__":
    main()
