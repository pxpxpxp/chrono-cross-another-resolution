"""Check a scoped HP spacing prototype against exact .888 staged menu blocks."""

import argparse
import ctypes
from ctypes.util import find_library
import hashlib
from pathlib import Path
import struct

from party_spacing import (
    BASE_PATCHES, PAYLOAD, decoded_overlay, parse, projection, raw_offset, require,
)

SLASH = bytes.fromhex("49 00 1d 00 d3 01 f6 34 05 0c 0d 00")
PARTY_SLASH = (0x3514, 0x3b60, 0x4138)
PARTY_SLASH_DX = -3
FOURTH_SLASH = 0x5f18
OTHER_SPRITE = 0x3f20
HP_WORDS = (
    (0x801d71b0 - 0x801d2800, 0x26c40024, 0x26c40022),
    (0x801d71dc - 0x801d2800, 0x26c40051, 0x26c4004f),
)


def repack(decoded):
    """Use the archived encoder's HC level and preserve the 1 KiB raw tail."""
    library = find_library("lz4")
    require(library is not None, "System liblz4 is required")
    lz4 = ctypes.CDLL(library)
    lz4.LZ4_compressBound.argtypes = (ctypes.c_int,)
    lz4.LZ4_compress_HC.argtypes = (
        ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    )
    body = bytes(decoded[:-1024])
    buffer = ctypes.create_string_buffer(lz4.LZ4_compressBound(len(body)))
    size = lz4.LZ4_compress_HC(body, buffer, len(body), len(buffer), 12)
    require(size > 0, "liblz4 could not compress the resource")
    padded = (size + 3) & ~3
    return (struct.pack("<4I", 16 + padded + 1024, len(decoded), size, 0) +
            buffer.raw[:size].ljust(padded, b"\0") + bytes(decoded[-1024:]))


def audit_patch(path, disc):
    patch = path.read_bytes()
    require(hashlib.sha256(patch).hexdigest() == BASE_PATCHES[disc],
            f"Disc {disc} needs the exact December 2 Lighter Pixel Font patch")
    _, _, _, commands = parse(patch)
    read = projection(patch, commands)

    def projected(lba, offset, size):
        return [read(raw_offset(lba, offset + n)) for n in range(size)]

    def payload(lba, offset, size):
        values = projected(lba, offset, size)
        require(None not in values, f"Unresolved BPS literals at sector {lba}")
        return bytes(values)

    def catalog(index):
        return int.from_bytes(payload(24, index * 4, 4), "little") & 0x7fffff

    def stage(index, head):
        first = catalog(index)
        sectors = catalog(index + 1) - first
        budget = sectors * PAYLOAD - head
        return first, budget, payload(first, head, budget)

    bank = catalog(6108)
    pointer, size = struct.unpack("<II", payload(bank, 32, 8))
    require((bank, pointer, size) == (5113, 0x804c3c10, 38904),
            "Unexpected expanded RAM graphics block descriptor")
    graphics = payload(bank, pointer - 0x80480000, size)
    require(all(graphics[k:k + 12] == SLASH for k in (*PARTY_SLASH, FOURTH_SLASH)),
            "Unexpected slash descriptor")
    require(graphics[OTHER_SPRITE:OTHER_SPRITE + 12] ==
            bytes.fromhex("49 00 00 00 1d 01 f6 34 07 08 0d 00"),
            "Unexpected adjacent sprite descriptor")
    prototype = bytearray(graphics)
    for offset in PARTY_SLASH:
        prototype[offset] += PARTY_SLASH_DX
    for index in (6186, 6190):
        first, budget, packed = stage(index, 0)
        original, origin = decoded_overlay(packed, size)
        require(original == graphics, "Staged graphics differ from the expanded RAM copy")
        shared = {j for j, value in enumerate(origin) if value == origin[PARTY_SLASH[0]]}
        require(shared == {*PARTY_SLASH, FOURTH_SLASH, OTHER_SPRITE},
                "Unexpected slash literal alias set")
        check_repack(packed, prototype, budget, size)
        print(f"Disc {disc} graphics at {first}: 3 slash descriptors, repack fits")

    for index in (6184, 6188):
        first, budget, packed = stage(index, 4096)
        original, _ = decoded_overlay(packed)
        code = bytearray(original)
        for pos, old, new in HP_WORDS:
            require(struct.unpack_from("<I", code, pos)[0] == old, "Unexpected HP instruction")
            struct.pack_into("<I", code, pos, new)
        check_repack(packed, code, budget, len(code))
        print(f"Disc {disc} code at {first}: 2 HP anchors, repack fits")

    direct = catalog(42)
    require(all(projected(direct, k, 1) == [None] for k in PARTY_SLASH) and
            projected(939, HP_WORDS[0][0], 1) == [None],
            "Unexpected dependency on clean disc source bytes")
    print(f"Disc {disc}: direct slash and current-HP bytes require the clean BIN.")


def check_repack(original, target, budget, size):
    packed = repack(target)
    rounded = (len(packed) + 7) & ~7
    free = budget - rounded
    require(0 <= free <= PAYLOAD - 8, "Repacked block changes its allocated sector count")
    decoded, _ = decoded_overlay(packed, size, check_in_place=True)
    require(decoded == target, "Repacked block did not round-trip")
    old_size, = struct.unpack_from("<I", original)
    require(not any(original[(old_size + 7) & ~7:]), "Unexpected old staged padding")
    print(f"  padded block {((old_size + 7) & ~7)} -> {rounded} bytes, {free} bytes free")
    return rounded


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    args = cli.parse_args()
    for disc, patch in enumerate((args.disc1, args.disc2), 1):
        audit_patch(patch, disc)


if __name__ == "__main__":
    main()
