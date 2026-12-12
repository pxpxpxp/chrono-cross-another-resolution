"""Type 125. Space the matched Equipment description baselines 12 output rows apart."""
from hashlib import sha256
from struct import pack_into
from equipped import branch
from menu_text_metrics import HELPER_BASE
from party_spacing import require


def space_lines(font):
    off = 0x8018f79c-HELPER_BASE
    require(sha256(font[off:off+0x124]).hexdigest() ==
            'e8896480693106c1a0893dd419829e86e34a0ec081d2ac2ebcb6d3c306c0f109',
            'Unexpected Type 124 matched record selector')
    # Keep the original width subtraction in the mode branch delay slot.
    # f8b0 restores a3/t0 and jumps to f694. f7d4 returns flags 9.
    words = [
        # Use the load delay for Y >> 1. Save it before a0 is reused.
        0x00052043,0x00410825,0xafa1003c,0xafa40064,
        0x24010153,0x0025102a,0x8fa100bc,0x24040002,
        branch(0x14240000,0xf7c0,0xf7dc),0x01039023,
        0x286100fa,branch(0x10200000,0xf7cc,0xf8b0),0x34420008,
        0x08063e2c,0x24020009,
        0x24040003,branch(0x10240000,0xf7e0,0xf7f8),0x38680120,0x24040004,
        branch(0x14240000,0xf7ec,0xf7d4),0x34420008,0x08063e2c,
        # Mode 3. X < 250 goes to the existing left panel behavior.
        0x286100fa,branch(0x14200000,0xf7fc,0xf828),0x24020008,
        0x01070825,branch(0x14200000,0xf808,0xf8b0),0x38a10164,
        branch(0x10200000,0xf810,0xf868),0x240100b6,  # X 288, Y 356 -> 182
        0x38a10174,branch(0x10200000,0xf81c,0xf868),0x240100c2,  # Y 372 -> 194
        0x08063e2c,
        # As at f7f8, a comparison in the jump delay slot also serves as
        # a direct branch target. Its result is dead on the jump path.
        0x286100f0,branch(0x10200000,0xf82c,0xf7d4),0x38610052,
        branch(0x14200000,0xf834,0xf8a8)
    ]
    for y in (212,260,308,332,356):
        words.append(0x38a10000 | y)
        pc = 0xf7a0+len(words)*4
        words.append(branch(0x10200000,pc,0xf860) if y!=356 else branch(0x14200000,pc,0xf8a8))
    words.extend((0x00050843,0x2421fffe,0x08063e2c,0xafa10064))
    require(0xf7a0+len(words)*4==0xf870, 'Selector length')
    result = bytearray(font)
    pack_into(f'<{len(words)}I',result,off+4,*words)
    # Mode 3 admits glyphs only through X 500. Protect overlong records
    # whose trailing glyphs can take the separate fallback path. a3 is
    # reloaded at f3f0 on an already emitted record and f8b0 otherwise.
    addr = 0x8018f3d4-HELPER_BASE
    require(font[addr-4:addr+32].hex() ==
            '3c00a18f0000000024084100ef00201000000000bc00b18f9000b68fb000a68fc000a78f',
            'Unexpected matched-record flag test')
    pack_into('<I',result,addr,0x290701f5)     # slti a3,t0,501
    pack_into('<I',result,addr+12,0x24e7ffff)  # 0 if inside, -1 if outside
    return bytes(result)
