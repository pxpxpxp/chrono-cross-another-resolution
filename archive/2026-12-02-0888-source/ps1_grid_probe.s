# Host-only. Branch from the page 13 CLUT mismatch, never install this address.
grid_probe:
    xori $at,$t1,0x3636
    bne $at,$zero,emit
    xori $at,$a2,44
    bne $at,$zero,emit
    lui $t2,0x2c90
    ori $t2,$t2,0x9090
    beq $t2,$v1,grid_bounds
    lui $t2,0x2c7a
    ori $t2,$t2,0x6aa5
    bne $t2,$v1,emit
    nop
grid_bounds:
    lw $t0,4($a0)
    lw $t1,12($a0)
    lw $t2,20($a0)
    lw $t3,28($a0)
    subu $t4,$t1,$t0
    addiu $at,$t4,-5
    sltiu $at,$at,5
    beq $at,$zero,emit
    addu $at,$t2,$t4
    bne $at,$t3,emit
    subu $t5,$t2,$t0
    andi $at,$t5,65535
    bne $at,$zero,emit
    srl $t5,$t5,16
    addiu $at,$t5,-7
    sltiu $at,$at,6
    beq $at,$zero,emit
    andi $t4,$t0,65535
    addiu $at,$t4,-100
    sltiu $at,$at,92
    beq $at,$zero,emit
    srl $t0,$t0,16
    addiu $at,$t0,-160
    sltiu $at,$at,245
    beq $at,$zero,emit
    addiu $t0,$t0,-7
    # ceil(raw Y/2) - 4. Center the shorter multiplication symbol.
    srl $t0,$t0,1
    sltiu $at,$t5,8
    addu $t0,$t0,$at
    addu $t2,$t0,$t5
    sh $t0,10($s2)
    sh $t0,18($s2)
    sh $t2,26($s2)
    beq $zero,$zero,emit
    sh $t2,34($s2)
