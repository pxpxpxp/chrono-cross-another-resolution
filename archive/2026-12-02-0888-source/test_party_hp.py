"""Differential test of the .888 card instructions and both experimental BPS streams."""
import argparse
import hashlib
from pathlib import Path
import struct
import zlib

from build_party_hp import BASE, CODE_SIZE, GRAPHICS_SIZE, adjust, resources
from build_equipment_spacing import Sectors, Target
from party_spacing import PAYLOAD, SECTOR_SIZE, decoded_overlay, seal, BASE_PATCHES


def trace(code, mode, strength, hp, maximum):
    """Step only the stat block, with one load delay and one branch delay on R3000A.

    Formatting and draw calls are observed at their interfaces. They are stubbed
    with caller-saved registers clobbered to catch invalid live ranges.
    """
    regs = [0] * 32
    regs[2], regs[4], regs[22], regs[23], regs[29] = 0x1000, 0x2000, 250, 42, 0x9000
    memory = {0x1000+11748: 0, 0x2000+22: maximum, 0x2000+184: hp,
              0x9000+124: mode, 0x9000+128: 0x1234}
    for i, value in enumerate((strength, 21, 87, 11, 16, 13)):
        memory[0x2000+24+i] = value
    pc = 0x801d7064
    pending = load = None
    drawn = []
    formatted = None
    for _ in range(256):
        if pc in (0x801d7304, 0x801d7308):
            return drawn
        if pc in (0x80029684, 0x801d61cc, 0x801d6300, 0x801d6490):
            if pc == 0x80029684:
                formatted = (regs[5], regs[6])
            else:
                drawn.append((regs[4], regs[5], formatted, pc, regs[7], memory[0x9010]))
            pc = regs[31]
            regs[1:16] = [-9999] * 15
            continue
        word, = struct.unpack_from("<I", code, pc-BASE)
        op, rs, rt, rd = word >> 26, word >> 21 & 31, word >> 16 & 31, word >> 11 & 31
        a, b = regs[rs], regs[rt]
        imm = (word & 65535) - ((word & 32768) << 1)
        next_pc = pc + 4 if pending is None else pending
        pending = None
        if load:
            regs[load[0]] = load[1]
            load = None
        if op in (33, 35, 36):
            load = (rt, memory[a+imm])
        elif op == 43:
            memory[a+imm] = b
        elif op == 3:
            regs[31] = pc + 8
            pending = 0x80000000 | (word & 0x03ffffff) << 2
        elif op in (1, 4, 5):
            if {1: a >= 0, 4: a == b, 5: a != b}[op]:
                pending = pc + 4 + imm*4
        elif op == 9:
            regs[rt] = a + imm
        elif op == 10:
            regs[rt] = int(a < imm)
        elif op == 11:
            regs[rt] = int((a & 0xffffffff) < (imm & 0xffffffff))
        elif op == 13:
            regs[rt] = a | (word & 65535)
        elif op == 15:
            regs[rt] = (word & 65535) << 16
        elif op == 0:
            shift = (word >> 6) & 31
            regs[rd] = {0: b << shift, 3: b >> shift, 33: a+b, 35: a-b,
                        42: int(a < b)}[word & 63]
        else:
            raise AssertionError(f"Unknown instruction at {pc:#x}")
        regs[0] = 0
        pc = next_pc
    raise AssertionError("Stat block did not return")


def test_code(original, revised):
    count = 0
    for mode in range(17):
        for strength in range(256):
            hp, maximum = ((0, 1), (8, 80), (98, 100), (243, 243),
                           (999, 999), (1000, 1200))[strength % 6]
            before = trace(original, mode, strength, hp, maximum)
            after = trace(revised, mode, strength, hp, maximum)
            assert len(before) == len(after) == (8 if mode < 3 or mode == 16 else 2)
            assert after[0][2][1] == min(hp, 999) and after[1][2][1] == min(maximum, 999)
            if len(after) == 8:
                assert after[2][2][1] == min(strength, 99)
            for i, (old, new) in enumerate(zip(before, after)):
                dx = -2 if mode == 0 and i in (0, 1, 3, 6) else 0
                assert new[0] == old[0] + dx and new[1:] == old[1:]
            count += 1
    print(f"{count} differential stat traces passed")


class GeneratedSource:
    """Exercise all source references without storing or distributing a disc."""

    def __init__(self, partial):
        self.partial = partial
        self.pattern = bytes(range(251)) * 32

    def __len__(self):
        return len(self.partial)

    def __getitem__(self, span):
        data = bytearray()
        start = span.start
        while start < span.stop:
            sector, offset = divmod(start, SECTOR_SIZE)
            length = min(span.stop - start, SECTOR_SIZE - offset)
            raw = self.partial.known.get(sector)
            if raw is None:
                phase = sector % 251
                raw = self.partial.known[938][:16] + self.pattern[phase:phase+SECTOR_SIZE-16]
            data.extend(raw[offset:offset+length])
            start += length
        return bytes(data)


def check_pair(patch, result, disc):
    assert hashlib.sha256(patch).hexdigest() == BASE_PATCHES[disc]
    base, code, graphics = resources(patch)
    revised, sprites = adjust(code, graphics)
    assert [i for i in range(GRAPHICS_SIZE) if graphics[i] != sprites[i]] == [0x3514]
    assert sprites[0x3514] == 70
    source = GeneratedSource(base.source)
    a, b = Target(source, patch), Target(source, result)
    assert a.header == b.header and patch[-12:-8] == result[-12:-8]
    before_crc = after_crc = differences = 0
    changed = set()
    for pos in range(0, a.size, 256*SECTOR_SIZE):
        length = min(a.size-pos, 256*SECTOR_SIZE)
        old, new = a.read(pos, length), b.read(pos, length)
        before_crc = zlib.crc32(old, before_crc)
        after_crc = zlib.crc32(new, after_crc)
        if old == new:
            continue
        for i in range(0, length, SECTOR_SIZE):
            left, right = old[i:i+SECTOR_SIZE], new[i:i+SECTOR_SIZE]
            if left != right:
                changed.add((pos+i)//SECTOR_SIZE)
                assert left[:24] == right[:24] and seal(left) == left and seal(right) == right
                differences += sum(x != y for x, y in zip(left, right))
    assert before_crc ^ after_crc == (int.from_bytes(patch[-8:-4], "little") ^
                                      int.from_bytes(result[-8:-4], "little"))
    assert (len(changed), differences) == (81, 152714)
    sectors = Sectors(b)
    for sector in (948, 5129):
        assert sectors.payload(sector, 0, PAYLOAD) == revised[9*PAYLOAD:10*PAYLOAD]
    for sector, offset in ((1068, 0), (5113, 0x43c10)):
        assert sectors.payload(sector, offset+6*PAYLOAD, PAYLOAD) == sprites[6*PAYLOAD:7*PAYLOAD]
    allowed = {36, 948, 5129, 1074, 5113 + (0x43c10+0x3514)//PAYLOAD}
    for index in (6184, 6188, 6186, 6190):
        record, following = struct.unpack("<II", sectors.payload(24, 4*index, 8))
        start, end = record & 0x7fffff, following & 0x7fffff
        prefix = 4096 if index in (6184, 6188) else 0
        data = sectors.payload(start, prefix, (end-start)*PAYLOAD-prefix)
        allowed.update(range(start+prefix//PAYLOAD, end))
        used = (int.from_bytes(data[:4], "little")+7) & ~7
        assert len(data)-used == (record >> 24)*8 and not any(data[used:])
        decoded = decoded_overlay(data, CODE_SIZE if prefix else GRAPHICS_SIZE, True)[0]
        assert decoded == (revised if prefix else sprites)
    assert changed <= allowed
    print(f"Disc {disc}: full synthetic replay, CRC difference and {len(changed)} sectors passed")
    return code, revised


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disc1", type=Path)
    cli.add_argument("disc2", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Use regular Python to retain test assertions")
    for number, path in enumerate((args.disc1, args.disc2), 1):
        candidate = args.output / f"Chrono_Cross_0888_Main_HP_Test_Disc{number}.bps"
        pair = check_pair(path.read_bytes(), candidate.read_bytes(), number)
        if number == 1:
            reference = pair
            test_code(*pair)
        else:
            assert pair == reference
