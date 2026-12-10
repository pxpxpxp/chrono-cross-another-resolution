"""Build a private .888 party-card spacing test from both archived BPS files."""

import argparse
from bisect import bisect_left
import hashlib
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "2026-11-24-0999L-source"))
from rebuild import SECTOR_SIZE, crc_delta, parse, projection, rewrite, seal

BASE_PATCHES = {
    1: "538eb0aa2441c76f8f289f51b019414a242aee95e1999896bc0ffcdb46141adc",
    2: "29d1b39ec4f3a1072e5786e7f2d217a0628e75d896a5ed6d8abbbf673ef0f3ce",
}
TEST_PATCHES = {
    1: "8bc04164a6d60cfb78d05f4b43fe1b48ac49af6524e21b734fd65956bb10c4b3",
    2: "8778a3e834ba93dc9c18a4f1706eb16ef97547fb9e95126e9376a34a47eafab6",
}
SOURCE_CRC = {1: 0xa07898cc, 2: 0xc7f6ab73}
PAYLOAD = 2048
INSTRUCTION = 0x801d7254 - 0x801d2800
ORIGINAL = struct.pack("<I", 0x26d3005d)
REPLACEMENT = struct.pack("<I", 0x26d3005b)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def decoded_overlay(packed, expected_size=145320, check_in_place=False):
    """Expand the native block while tracking the input origin of each byte."""
    end, size, compressed, reserved = struct.unpack_from("<4I", packed)
    require(reserved == 0 and size == expected_size and
            end == 16 + ((compressed + 3) & ~3) + 1024 <= len(packed),
            "Unexpected native menu block header")
    stream = packed[:16 + compressed]
    input_start = size - ((compressed + 3) & ~3) - 16
    cursor = 16
    decoded = bytearray()
    origins = []

    def length(value):
        nonlocal cursor
        if value == 15:
            while True:
                extra = stream[cursor]
                cursor += 1
                value += extra
                if extra != 255:
                    break
        return value

    while cursor < len(stream):
        token = stream[cursor]
        cursor += 1
        literals = length(token >> 4)
        require(cursor + literals <= len(stream), "Truncated menu literals")
        if check_in_place:
            require(len(decoded) <= input_start + cursor, "Menu literals overlap unread input")
        decoded.extend(stream[cursor:cursor + literals])
        origins.extend(range(cursor, cursor + literals))
        cursor += literals
        if cursor == len(stream):
            break
        distance, = struct.unpack_from("<H", stream, cursor)
        cursor += 2
        count = length(token & 15) + 4
        require(0 < distance <= len(decoded) and len(decoded) + count <= size - 1024,
                "Invalid menu back-reference")
        if check_in_place:
            require(len(decoded) + count <= input_start + cursor,
                    "Menu match overlaps unread input")
        for _ in range(count):
            decoded.append(decoded[-distance])
            origins.append(origins[-distance])
    decoded.extend(packed[end - 1024:end])
    origins.extend(range(end - 1024, end))
    require(len(decoded) == size, "Unexpected decoded menu size")
    return bytes(decoded), origins


def raw_offset(lba, offset):
    sector, within = divmod(offset, PAYLOAD)
    return (lba + sector) * SECTOR_SIZE + 24 + within


def plan(read):
    def payload(lba, offset, size):
        values = [read(raw_offset(lba, offset + i)) for i in range(size)]
        require(None not in values, f"Missing BPS literals at LBA {lba}, offset {offset}")
        return bytes(values)

    def catalog(index):
        return int.from_bytes(payload(24, 4 * index, 4), "little") & 0x7fffff

    bank = catalog(6108)
    address, size = struct.unpack("<II", payload(bank, 16, 8))
    require(bank == 5113 and address == 0x80482800 and size == 149416,
            "Unexpected expanded RAM menu descriptor")
    sites = [raw_offset(939, INSTRUCTION),
             raw_offset(bank, address - 0x80480000 + 4096 + INSTRUCTION)]

    for index in (6184, 6188):
        lba = catalog(index)
        count = catalog(index + 1) - lba
        require(count == 38, "Unexpected staged menu extent")
        packed = payload(lba, 4096, count * PAYLOAD - 4096)
        decoded, origins = decoded_overlay(packed)
        offset = origins[INSTRUCTION]
        require(decoded[INSTRUCTION:INSTRUCTION + 4] == ORIGINAL
                and origins.count(offset) == 1, "ACC/AGL coordinate is not an exclusive literal")
        revised = bytearray(packed)
        revised[offset] = REPLACEMENT[0]
        expected = decoded[:INSTRUCTION] + REPLACEMENT + decoded[INSTRUCTION + 4:]
        require(decoded_overlay(revised)[0] == expected, "Staged edit changed unrelated menu bytes")
        sites.append(raw_offset(lba, 4096 + offset))

    require(len({site // SECTOR_SIZE for site in sites}) == 4, "Overlapping menu copies")
    edits = {}
    blank = bytearray(SECTOR_SIZE)
    blank[1:11] = b"\xff" * 10
    blank[15] = 2
    sealed_blank = seal(blank)
    for site in sites:
        require(read(site) == ORIGINAL[0], "Unexpected ACC/AGL immediate at menu copy")
        start, within = divmod(site, SECTOR_SIZE)
        delta = bytearray(blank)
        delta[within] = ORIGINAL[0] ^ REPLACEMENT[0]
        # EDC and Reed-Solomon parity are linear over XOR for fixed Form 1 headers.
        # The archived parent used these same Form 1 copies.
        parity_delta = seal(delta)
        edits[site] = REPLACEMENT[0]
        for k in range(2072, SECTOR_SIZE):
            mask = parity_delta[k] ^ sealed_blank[k]
            if mask:
                position = start * SECTOR_SIZE + k
                old = read(position)
                require(old is not None, "Missing affected EDC/ECC byte in base BPS")
                edits[position] = old ^ mask
    return sites, edits


def verify_mapping(base, base_ops, output, output_ops, edits):
    """Compare source references, target references and literal spans independently."""
    before = projection(base, base_ops)
    after = projection(output, output_ops)
    keys = sorted(edits)
    changed = {}
    i = j = cursor = 0
    while i < len(base_ops) and j < len(output_ops):
        a, n, kind, ref, *_ = base_ops[i]
        b, m, new_kind, new_ref, *_ = output_ops[j]
        end = min(a + n, b + m)
        length = end - cursor
        ref += cursor - a
        new_ref += cursor - b
        if kind in (0, 2) and new_kind in (0, 2):
            require(ref == new_ref, "Unrelated source BPS mapping changed")
        elif kind == new_kind == 3:
            ix = bisect_left(keys, ref)
            require(ref == new_ref and (ix == len(keys) or keys[ix] >= ref + length),
                    "Target copy aliases an edited byte or changed its mapping")
        elif kind == new_kind == 1:
            original = base[ref:ref + length]
            revised = output[new_ref:new_ref + length]
            if original != revised:
                for k, (old, new) in enumerate(zip(original, revised)):
                    if old != new:
                        changed[cursor + k] = new
        else:
            require(kind in (1, 3) and new_kind in (1, 3), "Unknown source bytes changed")
            for k in range(cursor, end):
                old, new = before(k), after(k)
                require(old is not None and new is not None, "Unproven target mapping")
                if old != new:
                    changed[k] = new
        cursor = end
        i += cursor == a + n
        j += cursor == b + m
    require(i == len(base_ops) and j == len(output_ops) and changed == edits,
            "Output differs outside the planned disc bytes")


def build(path, disc):
    base = path.read_bytes()
    require(hashlib.sha256(base).hexdigest() == BASE_PATCHES[disc],
            f"Disc {disc} needs the exact December 2 Lighter Pixel Font BPS")
    size, target_size, header, commands = parse(base)
    read = projection(base, commands)
    sites, edits = plan(read)
    output = rewrite(base, header, commands, edits, read, target_size)
    new_size, new_target, new_header, new_commands = parse(output)
    require((size, target_size, header) == (new_size, new_target, new_header),
            "BPS sizes or metadata changed")
    source_crc, target_crc = struct.unpack_from("<II", base, len(base) - 12)
    revised_source_crc, revised_target_crc = struct.unpack_from("<II", output, len(output) - 12)
    require(source_crc == revised_source_crc == SOURCE_CRC[disc] and
            target_crc ^ crc_delta(target_size, {k: read(k) ^ v for k, v in edits.items()})
            == revised_target_crc, "BPS CRC mismatch")
    verify_mapping(base, commands, output, new_commands, edits)
    output_hash = hashlib.sha256(output).hexdigest()
    require(output_hash == TEST_PATCHES[disc], "BPS differs from the archived test candidate")
    sectors = ", ".join(str(site // SECTOR_SIZE) for site in sites)
    print(f"Disc {disc}: {len(edits)} verified changed raw bytes in sectors {sectors}.")
    print(f"Disc {disc}: BPS SHA-256 {output_hash}")
    return output


def main():
    if not __debug__:
        raise SystemExit("Run without -O to retain the BPS parser assertions.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    cli.add_argument("output", type=Path, help="New directory for both experimental BPS files")
    args = cli.parse_args()
    if args.output.exists():
        cli.error("output must be a new directory")
    outputs = [build(path, disc) for disc, path in enumerate((args.disc1, args.disc2), 1)]
    args.output.mkdir()
    for disc, output in enumerate(outputs, 1):
        path = args.output / f"Chrono_Cross_0888_Party_Spacing_Experimental_Disc{disc}.bps"
        with path.open("xb") as file:
            file.write(output)


if __name__ == "__main__":
    main()
