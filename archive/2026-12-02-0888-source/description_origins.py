"""Type 126. Set Equipment continuation Y at the two indexed text calls."""
from struct import pack_into, unpack_from

from build_party_hp import BASE
from party_spacing import PAYLOAD, require


def origins(code, sectors):
    # Direct and expanded copies are fully recoverable from both .888 BPS files.
    # Use the Type 124 helper here so the transform never moves the rows again.
    revised = bytearray(code)
    for pc, y, new_y in ((0x801e7004,340,340),(0x801e7028,356,364),(0x801e704c,372,388)):
        pos = pc-BASE
        require(unpack_from('<5I',code,pos-4)==
                (0x24050120,0x24060000|y,0x3c070080,0x0c0755f1,0x34e78080),
                'Equipment description call changed')
        pack_into('<H',revised,pos,new_y)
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
