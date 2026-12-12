"""Type 123. Lift only the five left equipped-name origins in the matched text path."""
from hashlib import sha256
from struct import pack_into, unpack_from
from menu_text_metrics import HELPER_BASE
from party_spacing import require

BEGIN = 0x8018f7e4
END = 0x8018f870
SIG = 'e120ef295cb953b2f6ed810b4585c91c05b663015fba3912bbcb6404e5d12216'


def branch(op,pc,dest):
    return op | (((dest-pc-4)//4) & 0xffff)


def lift(font):
    a,b=BEGIN-HELPER_BASE,END-HELPER_BASE
    require(sha256(font[a:b]).hexdigest()==SIG,'Unexpected dynamic draw selector')
    require(unpack_from('<4I',font,a-40)==(0x8fa100bc,0x24040002,0x14240007,0x01039023),
            'Changed mode load')
    # Reuse the common restores at f81c. The saved mode is still in at from
    # f7bc. f7dc sets v0=9. f818 preserves the original mode-4 flag merge.
    words=[
        0x24040003, branch(0x10240000,0xf7e8,0xf804), 0,
        0x24040004, branch(0x14240000,0xf7f4,0xf7dc), 0,
        0x08063e06, 0,  # j f818
        0x286100fa, branch(0x10200000,0xf808,0xf81c), 0x24020008,
        0x08063e0b, 0x286100f0, # j f82c, test X < 240
        *unpack_from('<5I',font,0x8018f818-HELPER_BASE),
        branch(0x10200000,0xf82c,0xf7dc), 0x38610052, # X=240..249, else X xor 82
        branch(0x14200000,0xf834,0xf8a8),
    ]
    for y in (212,260,308,332,356):
        words.append(0x38a10000|y)  # xori at,a1,source_y
        pc=(BEGIN&65535)+len(words)*4
        words.append(branch(0x10200000,pc,0xf860) if y!=356 else branch(0x14200000,pc,0xf8a8))
    # Keep original Y for the flag calculation and every other consumer.
    words.extend((0x00050843,0x2421fffe,0x08063e2a,0xafa10064))
    require(len(words)*4==b-a,'Selector length')
    result=bytearray(font)
    pack_into(f'<{len(words)}I',result,a,*words)
    return bytes(result)


def weapon_heading(sprites,sectors):
    # The p in Weapon extends two rows beyond the neighboring headings.
    # Preserve an empty row above a seven-pixel capital when names move up.
    offset=0x3de4
    require(unpack_from('<hhHHBBH',sprites,offset)==(35,-2,0x202b,0x36b6,46,12,12),
            'Unexpected Weapon heading')
    for sector,start in ((1068,0),(5113,0x43c10)):
        require(sectors.payload(sector,start+offset+2,2,b'\xfc\xff')==b'\xfe\xff',
                'Unexpected Weapon height')
    return sprites[:offset+2]+b'\xfc'+sprites[offset+3:]
