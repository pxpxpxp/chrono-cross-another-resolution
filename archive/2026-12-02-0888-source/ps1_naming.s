# The stock name overlay has its own ordering table and alternating banks.
# Reuse the allocated stack frame. The original epilogue restores fp and ra.
    sw $s0,32($sp)
    sw $s1,36($sp)
    sw $s2,40($sp)
    sw $s3,44($sp)
    sw $s4,48($sp)
    sw $s5,52($sp)
    sw $s6,56($sp)
    sw $s7,60($sp)
    lw $s5,200($sp)
    lw $s4,188($sp)
    ori $s3,$zero,0xc000
    addu $s3,$s4,$s3
# converter
# grid
    xori $at,$a2,124
    bne $at,$zero,filter
    lhu $t0,14($s2)
    addiu $at,$s7,-8
    sltiu $at,$at,3
    beq $at,$zero,filter
    xori $at,$t0,0x3231
    bne $at,$zero,filter
    nop
    beq $s1,$zero,emit
    or $t6,$zero,$zero
    beq $zero,$zero,make_pair
    or $t8,$v1,$zero
# restore
ret_name:
    sw $s1,204($sp)
    subu $t0,$s2,$s4
    lui $t1,0x801e
    sw $t0,-24572($t1)
    lw $s0,32($sp)
    lw $s1,36($sp)
    lw $s2,40($sp)
    lw $s3,44($sp)
    lw $s4,48($sp)
    lw $s5,52($sp)
    lw $s6,56($sp)
    lw $s7,60($sp)
    j 0x801d759c
    or $fp,$sp,$zero
