"""Type 128. Match the Equipment digit guard to both Recovery callers."""
from menu_text_metrics import HELPER_BASE
from row_fit import BRIDGE, MAIN_BASE, ROW, change

CHECK = 0x8018bacc
SKIP = 0x8018b364
ENTRY = HELPER_BASE + BRIDGE


def branch(op, pc, target):
    delta = target - pc - 4
    assert delta % 4 == 0 and -131072 <= delta < 131072
    return op | ((delta // 4) & 65535)


def fit_main(data):
    # Mode 3 only. Branch delay at b350 is harmless on the Y=60 path.
    # Keep the original Y=84 window and single ASCII digit test intact.
    return change(data, MAIN_BASE, {
        0x8018b33c: (0x268fff50, 0x268fff4e),  # t7 = x - 178
        0x8018b348: (0x2de10018, 0x2661ffc4),  # at = y - 60
        0x8018b34c: (0x10200005, branch(0x10200000, 0x8018b34c, ENTRY)),
        0x8018b350: (0x2661ffc4, 0x2421ffe8),  # at = y - 84
        0x8018b354: (0x102001dd, branch(0x14200000, 0x8018b354, SKIP)),
        0x8018b358: (0x2421ffe8, 0x25ef0002),  # restore x - 176 for Y=84
        0x8018b35c: (0x102001db, branch(0x10000000, 0x8018b35c, ENTRY)),
        # Both rows can now use the same 185,193,201 positions.
        0x8018bb48: (0x08000000 | ((ENTRY >> 2) & 0x3ffffff), 0),
    })


def fit_font(data):
    # Reuse the five Type 121 words without moving any glyph data.
    # The two Recovery callers use 192/200 and 178/186/194.
    words = (
        0x2de10018,  # unsigned offset < 24
        branch(0x10200000, ENTRY+4, SKIP),
        0,
        0x08000000 | ((CHECK >> 2) & 0x3ffffff),
        0,
    )
    return change(data, HELPER_BASE, {ENTRY+4*i: (old, new)
                                      for i, (old, new) in enumerate(zip(ROW, words))})
