"""Type 126. Set Equipment continuation Y at the two indexed text calls."""
from struct import pack_into, unpack_from

from build_party_hp import BASE
from party_spacing import PAYLOAD, require


def origins(code, sectors, items=False):
    # Direct and expanded copies are fully recoverable from both .888 BPS files.
    # Use the Type 124 helper here so the transform never moves the rows again.
    revised = bytearray(code)
    for pc, y, new_y in ((0x801e7004,340,340),(0x801e7028,356,364),(0x801e704c,372,388)):
        pos = pc-BASE
        require(unpack_from('<5I',code,pos-4)==
                (0x24050120,0x24060000|y,0x3c070080,0x0c0755f1,0x34e78080),
                'Equipment description call changed')
        pack_into('<H',revised,pos,new_y)
    if items:
        revised = item_title(revised)
    start = 41*PAYLOAD
    end = start+PAYLOAD
    require(code[:start]==revised[:start] and code[end:]==revised[end:],
            'Edit outside Equipment sector')
    for sector in (980,5161):
        require(sectors.payload(sector,0,PAYLOAD,revised[start:end])==code[start:end],
                'Equipment overlay copies disagree')
    return bytes(revised)


def percent(main):
    """Include the existing 78th descriptor in mode 3 at raw Y 340..364."""
    from hashlib import sha256
    from equipped import branch
    start,stop = 0xd738-0xa200,0xd7ac-0xa200
    require(sha256(main[start:stop]).hexdigest()==
            'a922e44db030665edc3554db898fe9eb3894fffe504e53c5c50ad91533ab4e54',
            'Unexpected primitive selector')
    require(unpack_from('<HH',main,0x3c5c+77*4)==(0x4129,16<<11|12<<7|37),
            'Unexpected percent glyph')
    # Compare registers directly instead of xor, sltiu, bnez. Preserve
    # length and page checks, including the separate mode 6 page.
    words = [
        branch(0x10c10000,0xd738,0xd744),0x24020004,0x24020009,
        0x02a2082b,branch(0x14200000,0xd748,0xd8e4),0x24020001,
        0x3c012c00,branch(0x14c10000,0xd754,0xd760),0x24040006,0x96340012,
        branch(0x12c40000,0xd760,0xd76c),0x2404000a,0x24040008,
        0x3281019f,branch(0x14240000,0xd770,0xd8e4),0x24010007,
        # Mode 7 always uses 78. Other modes default to 77.
        branch(0x12c10000,0xd778,0xd79c),0x2408004e,0x24010003,
        branch(0x16c10000,0xd784,0xd79c),0x2408004d,
        # s7 holds packed XY. Add 1 only for the first two row heights.
        0x00170c02,0x2421feac,0x2c210019,0x01014021,
        0x3c018019,0x2425df94,0x2427de5e,0x24040000,
    ]
    require(start+4*len(words)==stop,'Unexpected selector size')
    out = bytearray(main)
    pack_into(f'<{len(words)}I',out,start,*words)
    return bytes(out)


def small_gaps(font):
    """Keep the glyphs intact and change only the tall role below 8/8."""
    from menu_type import index
    result = bytearray(font)
    for ch,expected in (('(',0x55),('%',0xaa)):
        pos = index(1,ch)+3
        require(result[pos]==expected,'Unexpected punctuation advance')
        result[pos] += 0x10
    return bytes(result)


def item_title(code):
    """Type 127. Center only Items string index 153 within the 256-unit frame."""
    from hashlib import sha256
    pos = 0x801e7784-BASE
    require(sha256(code[pos:pos+76]).hexdigest() ==
            'a1e57a49809c7a6dbd99e36af252685a659ac91b0e341250e46ec7765e7972fc',
            'Items description loop changed')
    # s2 already holds the neutral text color across the preceding calls.
    require(unpack_from('<2I',code,0x801e7664-BASE)==(0x3c120080,0x36528080),
            'Unexpected Items color setup')
    words = (
        0x12200012, 0x00111040,  # skip slot zero, v0 = 2 * slot
        0x00519821, 0x3c14801f,  # s3 = first string index, s4 = bank base high
        0x26d0ffd0,              # s0 = panel Y - 48
        0x8e844440, 0x02602821,  # a0 = bank, a1 = s3
        0x0c075a2a, 0x26730001,  # lookup, advance index in delay slot
        0x00402021, 0x2402009a,  # a0 = text, compare next index with 154
        0x16620002, 0x26e50008,  # all rows default to panel X + 8
        0x26e5002e,              # only string 153 gets panel X + 46
        0x26060040,              # a2 = panel Y + 16, 40, 64
        0x0c0755f1, 0x02403821,  # draw, a3 = s2
        0x1616fff3, 0x26100018,  # loop to 0x801e7798 until s0 == panel Y
    )
    result = bytearray(code)
    pack_into('<19I',result,pos,*words)
    return bytes(result)
