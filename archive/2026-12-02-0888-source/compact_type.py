"""Keep December 2 advances at 6/8 and 7/8, and Type 37 at 8/8 and above."""
import struct

from letterforms import OPTIONS, design, original, pack
from menu_text_metrics import HELPER_BASE
from menu_type import index, search
from party_spacing import require
from status_spacing import RUNS

# Each descriptor carries the two advances in its upper and lower nibbles.
# Both loops execute in the original space. $7 holds the shift for measurement.
# Drawing uses $11 as the string cursor and $12 for the next pen.
# Both branches retain the original destinations. Respect R3000 load delays.
WORDS = {
    0x8019139c: (0, 0x2cc70008),             # sltiu a3,a2,8
    0x801913a4: (0, 0x00073880),             # sll a3,a3,2
    0x801913c8: (0x24070001, 0),
    0x801913e4: (0x1527000c, 0x1120000c),  # beq t1,zero,invalid
    0x801913e8: (0, 0x00020880),             # sll at,v0,2 (v0 is a byte)
    0x801913ec: (0x304100ff, 0x00a10821),
    0x801913f0: (0x00010880, 0x9021ff83),
    0x801913f4: (0x00a10821, 0x24840001),
    0x801913f8: (0x9021ff83, 0x00e10806),  # srlv at,at,a3
    0x801913fc: (0, 0x3021000f),
    0x8019140c: (0x24840001, 0),
    0x80191558: (0x240b0000, 0x03e05825),  # move t3,ra
    0x801916f0: (0x15a0ffa7, 0x15a0ffa5),  # next run begins at 0x80191588
    0x801916f8: (0x9181ff83, 0x01802825),  # pen = saved next pen
    0x801916fc: (0, 0x256b0001),
    0x80191700: (0x00a12821, 0x916c0000),
    0x80191704: (0x256b0001, 0),
    0x80191708: (0x03eb0821, 0x1580ff94),
    0x8019170c: (0x902c0000, 0),
    0x80191714: (0x1580ff91, 0),
}


# Repacking makes room at the end of the existing helper. Occupancy is
# checked before writing. Nothing allocates RAM or changes module length.
TAIL = RUNS + 592*4


def jump(pc):
    return 0x08000000 | ((pc >> 2) & 0x03ffffff)


# $31 is scratch once the pointer moves to $11. Use an unlimited right edge
# except for compressed letters, digits and the five punctuation marks that
# touched adjacent text. The step is at least 3 for these glyphs.
def guarded(ch):
    return ch.isascii() and (ch.isalnum() or ch in "!'-./")


SETUP = (
    0x2e590008, 0x13200013, 0x241fffff,  # bypass at 8/8 or above
    0x35810020, 0x2421ff9f, 0x2c21001a,  # (ch | 32) - 97 < 26, unsigned
    0x2599ffd3, 0x2f39000d, 0x00390825,  # '-' through '9'
    0x2599ffdf, 0x2f390001, 0x00390825,  # '!'
    0x2599ffd9, 0x2f390001, 0x00390825,  # apostrophe
    0x10200005, 0x241fffff,               # default UINT_MAX
    0x03920018, 0x0000f812, 0x001ff8c2, 0x27ffffff,
    0x97c1ff80, 0x03806025,               # first run, save next pen
    0x00010880, 0x00c10821, 0x242e0003,  # run address + 3
    0x11a00003, 0x02a07825,               # skip spaces
    jump(0x80191588), 0,
    jump(0x801916f8), 0,
)
DRAW = (
    0x000c0880, 0x0081f021, 0x93cdff82, 0x93dcff83,
    0x2e410008, 0x00010880, 0x003ce006, 0x339c000f,
    jump(HELPER_BASE+TAIL), 0x00bce021, 0,
    # Load right and left, then calculate the same two scaled endpoints.
    0x91c1fffe, 0x91d8fffd, 0x00a10821, 0x00320018,
    0x00b8c021, 0x00000812, 0x0001c8c2, 0x03f9e02b,
    0x03120018, 0x033cc823, 0x0000c012, 0x0018c0c2,
    # End can exceed the cap by at most one. Left can at most equal it.
    # Then preserve the renderer's one-pixel minimum.
    0x031f082b, 0x0301c021, 0x2718ffff,
    0x03190826, 0x2c210001, 0x0321c821, 0,
)
require(0x8019155c + 4*len(DRAW) == 0x801915d4, "Draw block extent")


def with_serifs(font):
    out = bytearray(font)
    for r in (0,1):
        pos = index(r,'I')+3
        require(font[pos] == 3, "Unexpected capital I")
        out[pos] = 4
    return bytes(out)


def encode(font, regular, forms, prefix=()):
    font, regular = with_serifs(font), with_serifs(regular)
    result = bytearray(font)
    flat, offsets = pack(forms)
    require(len(flat)+len(prefix) <= 592 and len(SETUP) <= 34, "Runs and code overlap")
    struct.pack_into(f"<{len(SETUP)}I", result, TAIL, *SETUP)
    if prefix:
        start = TAIL - len(prefix)*4
        struct.pack_into(f"<{len(prefix)}I", result, start, *prefix)
    for address, (old, new) in WORDS.items():
        offset = address - HELPER_BASE
        require(struct.unpack_from('<I', font, offset)[0] == old, "Unexpected font code")
        struct.pack_into('<I', result, offset, new)
    draw = list(DRAW)
    draw[8] = jump(HELPER_BASE+TAIL-len(prefix)*4)
    struct.pack_into("<30I", result, 0x8019155c-HELPER_BASE, *draw)
    for key, runs in forms.items():
        loc = index(*key)
        normal, small = regular[loc+3], font[loc+3]
        require(0 < normal <= small < 16 and len(runs) == len(set(runs)), "Bad descriptor")
        struct.pack_into('<HBB', result, loc, offsets[key], len(runs), small*16+normal)
    for i, run in enumerate(flat):
        struct.pack_into('BBBB', result, RUNS+4*i, *run)
    for key, runs in forms.items():
        require(sorted(original(result, *key)) == sorted(runs), "Run sharing failed")
    return bytes(result)


def single(font, scale):
    result = bytearray(font)
    for role in range(2):
        for c in map(chr, range(32, 127)):
            pos = index(role, c)+3
            result[pos] = (font[pos] >> (4 if scale < 8 else 0)) & 15
    return bytes(result)


def candidate(main, font, number):
    regular, report = search(main, font)
    require(report['selected'] == 37 and 41 <= number <= 80, "Wrong tracking or pass")
    return encode(font, regular, design(font, OPTIONS[number-41]))
