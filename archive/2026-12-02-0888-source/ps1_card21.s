# R20 has checked the quad length, opcode, palette and top UV.
# v1 = ((bottom left UV - top left UV) XOR 0x0f00).
# The branch delay slot loads the destination bottom Y into a2.
# The old title substitution entry at 801f4f10 has no remaining callers.
    xori v1,v1,0x1f00
    bne v1,zero,finish
    subu v1,a2,a3
    xori v1,v1,8
    bne v1,zero,finish
    xori at,a1,0x1786
    beq at,zero,curved
    xori at,a1,0x1751
    beq at,zero,curved
    xori at,a1,0x02c1
    beq at,zero,curved
    xori at,a1,0x179f
    bne at,zero,finish
    nop
curved:
    # Keep the original top and both X edges. Reduce the emitted quad to
    # seven rows by removing the dim eighth row at the bottom. Sample the
    # inner 14 source rows 2:1, matching R20's phase for E, L, T and 2.
    # a2 contains the previous bottom Y from the branch delay slot.
    lhu a0,20(s3)
    lhu a3,28(s3)
    lhu v1,36(s3)
    addiu a2,a2,-1
    addiu a1,a1,256
    addiu a0,a0,256
    addiu a3,a3,-256
    addiu v1,v1,-256
    sh a1,12(s3)
    sh a0,20(s3)
    sh a3,28(s3)
    sh v1,36(s3)
    sh a2,26(s3)
    sh a2,34(s3)
finish:
    j 0x801f5a64
    nop
