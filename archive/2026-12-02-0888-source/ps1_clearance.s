# Reachable only from the converted FT4/sprite path. No new SDK calls.
.set noreorder
.set noat
party_rule:
    # Exact neutral party-card rule. Reduce its brightness, leaving the
    # gap to HP intact. The other bars on this page have different UVs.
    lui $at,0x2c80
    ori $at,$at,0x8080
    bne $v1,$at,emit
    andi $at,$s7,0x19f
    xori $at,$at,13
    bne $at,$zero,emit
    nop
    lhu $t2,36($s2)
    ori $t3,$zero,0x13b8
    bne $t2,$t3,emit
    lui $t4,0x2c48
    ori $t4,$t4,0x4848
    beq $zero,$zero,emit
    sw $t4,4($s2)
names:
    # Page 8 in Equipment. Left-hand X interval, then five name bands
    # including apostrophes, periods and other nonzero Y bearings.
    andi $at,$s7,0x19f
    xori $at,$at,8
    bne $at,$zero,filter
    lui $t0,0x8019
    lw $t0,-8192($t0)
    lhu $t1,8($s2)
    xori $at,$t0,3
    bne $at,$zero,filter
    addiu $t1,$t1,-81
    sltiu $at,$t1,135
    beq $at,$zero,filter
    lhu $t2,10($s2)
    addiu $t3,$zero,106
    addiu $t4,$zero,5
band:
    subu $t5,$t2,$t3
    sltiu $at,$t5,7
    bne $at,$zero,lift
    sltiu $at,$t3,154
    addiu $t4,$t4,-1
    beq $t4,$zero,filter
    addiu $t3,$t3,12
    beq $at,$zero,band
    nop
    beq $zero,$zero,band
    addiu $t3,$t3,12
lift:
    addiu $t0,$s2,10
    addiu $t1,$s2,42
corner:
    lhu $t2,0($t0)
    addiu $t0,$t0,8
    addiu $t2,$t2,-2
    bne $t0,$t1,corner
    sh $t2,-8($t0)
    beq $zero,$zero,filter
    nop
