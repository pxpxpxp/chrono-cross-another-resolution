# R16 disabled the font substitution call. Skip the old register shuffle.
# s0, s1 and t9 already hold the constants from the converter prologue.
    j 0x801f56b0
    nop
# A flat packet has finished copying and halving its XY coordinates.
# Only change the destination packet. Never advance the source pointer.
phase:
    addiu at,zero,9
    bne s5,at,finish
    srl v1,t5,24
    xori v1,v1,0x2c
    bne v1,zero,finish
    nop
    lhu v1,14(s3)
    lhu a1,12(s3)
    xori v1,v1,0x2c3c
    bne v1,zero,finish
    lhu a2,28(s3)
    lhu a3,10(s3)
    subu v1,a2,a1
    xori v1,v1,0xf00
    bne v1,zero,finish
    lhu a2,26(s3)
    lhu a0,20(s3)
    subu v1,a2,a3
    xori v1,v1,7
    bne v1,zero,finish
    addiu a1,a1,256
    addiu a0,a0,256
    sh a1,12(s3)
    sh a0,20(s3)
finish:
    j 0x801f5a64
    nop
# dispatch
    beq zero,zero,phase
    sw at,44(sp)
