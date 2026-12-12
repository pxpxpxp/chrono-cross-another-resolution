"""Type 124. Stabilize the Controller and Customize labels on the mode 5 table route."""
from hashlib import sha256
from struct import pack_into,unpack_from

from compact_type import jump
from menu_text_metrics import HELPER_BASE
from menu_caller import MAIN
from party_spacing import require


def fixed(main,font):
    start=0x80190794-HELPER_BASE
    gate=0x8019087c-HELPER_BASE
    labels=b'Controller\0Analog Controller (DUALSHOCK\0)\0'
    require(main[0x8018dd3b-MAIN:][:len(labels)]==labels,'Controller literals moved')
    require(main[0x3aa5:0x3aaf]==b'Customize\0','Customize literal moved')
    other=0x8019084c-HELPER_BASE
    require(unpack_from('<II',font,other)==(0x16e1000d,0x2416000a) and
            font[start-4:start]==bytes(4),'Unexpected mode dispatch')
    require(sha256(font[start:start+84]).hexdigest()==
            '5d3a9fb3c089788da868e6420b435f9a790c847f7f253963f8f4e823d6584ac1',
            'Unexpected width selector')
    require(unpack_from('<6I',font,gate)==(0x08064238,0x01e01025,0x24170001,
            0x24030000,0x08064238,0x01e01025),'Unexpected common table path')
    # Mode 7 retains scale 8. Other modes start at 10. Preserve t7, the
    # stock cursor increment, separately from the budget passed to fit.
    words=(
        0x24010007, 0x12e10018, 0x24160008,  # 0798 beq s7,at,07fc
        0x24010005, 0x16e10015, 0x2416000a,  # 07a4 bne s7,at,07fc
        0x3c01801a, 0x8c22d1c8, 0x3c018019,
        0x10400010, 0x2421dd46,              # null context exits via 07fc
        0x8c44000c, 0x24170001, 0x38840005,  # role 1, a0 = layout xor 5
        0x12a10044, 0x240200af,              # 07cc prefix -> 08e0 with 175
        0x2421fff5, 0x12a10041, 0x2402003a,  # 07d8 title -> 08e0 with 58
        jump(0x8019087c), 0x2421ff6a,        # at = Customize
    )
    new=bytearray(font)
    # Clear the optional width override in the existing range-check delay
    # slot. Modes 6 and 7 assign this value again when required.
    pack_into('<I',new,start-4,0x24030000)
    pack_into('<21I',new,start,*words)
    # All arrivals at 084c already have s6=10. Move the role selection
    # into its delay slot and share the original 088c default-width tail.
    pack_into('<II',new,other,0x16e1000f,0x24170001)
    # Compare the Customize pointer before falling back to its two-line
    # matcher on layout 5. Other layouts retain the table width.
    pack_into('<4I',new,gate,0x12a10018,0x2402003c,0x10800cea,0)
    return bytes(new)
