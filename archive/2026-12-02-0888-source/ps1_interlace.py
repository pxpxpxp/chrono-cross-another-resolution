"""PS1 Layout 480i restores the original overlay's direct display and draw paths."""
from struct import pack, unpack_from

from build_menu_type import replace
from build_party_hp import BASE
from party_spacing import PAYLOAD, require

DISP, DRAW, SUBMIT = 0x800127e0, 0x80012614, 0x800125a4
CALLS = {
    0x801d392c: (0x801d2320, DISP),
    0x801d3938: (0x801d2284, DRAW),
    0x801d3954: (0x801f54f4, SUBMIT),
    0x801d3994: (0x801f54f4, SUBMIT),
    0x801d3ea8: (0x801d2320, DISP),
    0x801d3eb4: (0x801f532c, DRAW),
    0x801d4b44: (0x801f53e0, DISP),
    0x801d4b54: (0x801f5b38, DRAW),
    0x801d4b64: (0x801f54f4, SUBMIT),
    0x801d4e4c: (0x801f53e0, DISP),
    0x801d4e58: (0x801f5b38, DRAW),
    0x801d4e64: (0x801f54f4, SUBMIT),
}
SECTORS = (2, 4, 13, 68)


def jal(pc):
    return 0x0c000000 | ((pc >> 2) & 0x3ffffff)


def native(s, code):
    # Both memory paths converge here, including 80480860 -> 80480ce0.
    # Keep the expanded wrapper and restore table intact. Tail-call DrawOTag
    # with the incoming a0/ra, so the compact hooks never install.
    # There is no compact list to release. After the existing GPU drain and
    # blanking call, return directly to the original menu cleanup.
    # Keep 3ec0 and the RAM-specific restore table in their original pairing.
    edits = {0x801f4c10: (0x27bdffc0, 0x08004969),
             0x801d3f34: (jal(0x801f5304),jal(0x8003ccb0)),
             0x801f4c14: (0xafbf001c, 0),
             0x801d94a0: (0x241100e0, 0x241101c0)}
    edits.update({pc:(jal(old),jal(new)) for pc,(old,new) in CALLS.items()})
    require(unpack_from('<I',code,0x16c0)[0]==jal(0x801f4c10),'Unexpected draw wrapper')
    require(s.payload(5122,0x6c0,4)==pack('<I',jal(0x80480860)),'Unexpected cache wrapper')
    for pc, (old,new) in edits.items():
        pos = pc-BASE
        require(pos//PAYLOAD in SECTORS,'Unaudited sector')
        a,b = pack('<I',old),pack('<I',new)
        code = replace(code,pos,a,b)
        for first in (939,5120):
            require(s.payload(first,pos,4,b)==a,'Different direct/cached render call')
    return code
