# R25. Leave the non-WIND path at its original cost and location.
    # Incoming FT4s load t1 in the preceding delay slot.
    andi $t7,$s7,0x19f
    srl $t8,$t1,16
    xori $at,$t8,0x34f6
    beq $at,$zero,wind
    # Existing xori at 8018adb0 fills this branch delay slot.

# helper
# Existing R13 party-rule test first. Keep the masked page for filter.
wind:
    andi $t0,$t1,65535
    xori $at,$t0,0x1158
    beq $at,$zero,party_rule
    andi $t7,$s7,0x19f
    xori $at,$t7,13
    bne $at,$zero,filter
    srl $at,$v1,24
    xori $at,$at,44
    bne $at,$zero,filter
    lhu $t2,28($s2)
    # UV height before the 240p conversion. Other WIND art returns
    # to the 1.5 filter, including all status numbers and window edges.
    addiu $t3,$t0,HEIGHT_BYTES
    bne $t2,$t3,filter
    nop
    # Each beq delay slot is the next xori. The last slot is a nop.
    CHECK_TITLES
    nop
    beq $zero,$zero,filter
    nop
matched:
    # Preserve gains during transitions and the packet's own position.
    # One row per texel, with no second pass, also on capacity retry.
    lhu $t2,10($s2)
    nop
    addiu $t2,$t2,HEIGHT
    sh $t2,26($s2)
    beq $zero,$zero,emit
    sh $t2,34($s2)
