"""Type 121. Keep the two-digit stat gutter and align Controller captions."""
from struct import pack_into, unpack_from

from compact_type import TAIL, jump
from menu_text_metrics import HELPER_BASE
from optical import PREFIX, candidate as optical
from party_spacing import require
from status_spacing import RUNS, DESCRIPTORS

MAIN_BASE = 0x8018a200
# Place the row selector after the final glyph and before the Type 112
# single-digit guard. The caller already tail-calls this same helper.
BRIDGE = TAIL - (len(PREFIX) + 5)*4
ROW = (
    0x2e630054,  # sltiu v1,s3,84  (prior digit guard admits only Y=60,84)
    0x2def0002,  # sltiu t7,t7,2   (slots 0 and 1)
    0x01e37824,  # and t7,t7,v1    (retain old spacing on Y=60)
    jump(0x8018bb54),
    0x018f6021,  # addu t4,t4,t7   (base now 185, not 186)
)
CAPTIONS = {
    0x80192350: (0x24060181,0x24060182),  # START at 386
    0x80192358: (0x2406017f,0x2406017e),  # SELECT at 382
    0x8019235c: (0x24e70006,0x24e70002),  # small caps share tall baseline
}


def change(module, base, changes):
    result=bytearray(module)
    for pc,(old,new) in changes.items():
        require(unpack_from('<I',module,pc-base)[0]==old, f'Unexpected instruction {pc:#x}')
        pack_into('<I',result,pc-base,new)
    return bytes(result)


def row_main(main):
    # Keep 8018baec intact. It doubles as an independent function entry.
    return change(main,MAIN_BASE,{
        0x8018bb48:(0x000f60c0,jump(HELPER_BASE+BRIDGE)),
        0x8018bb4c:(0x000f7842,0x000f60c0), # sll t4,t7,3 in jump delay
        0x8018bb50:(0x018f6023,0),
        0x8018bb54:(0x259400ba,0x259400b9),
    })


def row_font(parent):
    require(BRIDGE+len(ROW)*4==TAIL-len(PREFIX)*4, 'Guard overlap')
    for i in range(190):
        start,n=unpack_from('<HB',parent,DESCRIPTORS+4*i)
        require(RUNS+4*(start+n)<=BRIDGE, 'Glyph overlap')
    font=bytearray(change(parent,HELPER_BASE,CAPTIONS))
    pack_into('<5I',font,BRIDGE,*ROW)
    return bytes(font)


def candidate(main, old):
    return row_font(optical(main,old,112))
