# Enter after .888's GPU drain and scratch acquisition.
# s5 = ordering table, s4 = owned bank, s3 = exclusive end.
# Keep the native texture, palette, horizontal coordinates and packet order.
.set noreorder
.set noat
    or $s2,$s4,$zero
    addiu $s6,$zero,4096
    or $s7,$zero,$zero
    lui $t9,0x8000
    lui $s0,0x8020
    sltu $at,$s4,$t9
    bne $at,$zero,fail
    sltu $at,$s0,$s3
    bne $at,$zero,fail
    andi $at,$s4,3
    bne $at,$zero,fail
    nop
node:
    beq $s6,$zero,fail
    addiu $s6,$s6,-1
    andi $at,$s5,3
    bne $at,$zero,fail
    sltu $at,$s5,$t9
    bne $at,$zero,fail
    sltu $at,$s5,$s0
    beq $at,$zero,fail
    nop
    lw $fp,0($s5)
    addiu $a0,$s5,4
    srl $a1,$fp,24
    sll $a1,$a1,2
    addu $a1,$a0,$a1
    sltu $at,$s0,$a1
    bne $at,$zero,fail
    sltu $at,$s5,$s3
    beq $at,$zero,command
    sltu $at,$s4,$a1
    bne $at,$zero,fail
    nop
command:
    beq $a0,$a1,next
    nop
    lw $v1,0($a0)
    addiu $a3,$zero,4
    srl $a2,$v1,24
    sltiu $at,$a2,32
    bne $at,$zero,control
    sltiu $at,$a2,64
    bne $at,$zero,polygon
    sltiu $at,$a2,96
    bne $at,$zero,line
    sltiu $at,$a2,128
    bne $at,$zero,rectangle
    sltiu $at,$a2,160
    bne $at,$zero,copy
    addiu $a3,$zero,16
    sltiu $at,$a2,224
    bne $at,$zero,fail
    addiu $a3,$zero,4
    beq $zero,$zero,copy
    nop
control:
    xori $at,$a2,2
    bne $at,$zero,copy
    nop
    beq $zero,$zero,copy
    addiu $a3,$zero,12
polygon:
    andi $t0,$a2,4
    andi $t1,$a2,16
    srl $t1,$t1,2
    addu $t0,$t0,$t1
    addiu $t0,$t0,4
    sll $a3,$t0,1
    addu $a3,$a3,$t0
    subu $a3,$a3,$t1
    andi $at,$a2,8
    beq $at,$zero,copy
    addiu $a3,$a3,4
    beq $zero,$zero,copy
    addu $a3,$a3,$t0
line:
    andi $t0,$a2,16
    srl $t0,$t0,2
    addiu $t0,$t0,4
    addiu $a3,$t0,8
    andi $at,$a2,8
    subu $a3,$a3,$t1
    beq $at,$zero,copy
    lui $t1,0xf000
    ori $t1,$t1,0xf000
    lui $t2,0x5000
    ori $t2,$t2,0x5000
polyline:
    addu $t3,$a0,$a3
    sltu $at,$t3,$a1
    beq $at,$zero,fail
    nop
    lw $t4,0($t3)
    nop
    and $t4,$t4,$t1
    beq $t4,$t2,copy
    addiu $a3,$a3,4
    addiu $a3,$a3,-4
    beq $zero,$zero,polyline
    addu $a3,$a3,$t0
rectangle:
    andi $t0,$a2,4
    addiu $a3,$t0,8
    andi $t1,$a2,24
    bne $t1,$zero,fixed
    addiu $t2,$zero,1
    addiu $a3,$a3,4
    addu $t3,$a0,$a3
    sltu $at,$a1,$t3
    bne $at,$zero,fail
    nop
    lhu $t2,-4($t3)
    lhu $t3,-2($t3)
    beq $zero,$zero,dimensions
    nop
fixed:
    xori $at,$t1,8
    beq $at,$zero,dimensions
    addiu $t3,$zero,1
    addiu $t2,$t1,-8
    or $t3,$t2,$zero
dimensions:
    addu $t4,$a0,$a3
    sltu $at,$a1,$t4
    bne $at,$zero,fail
    addiu $v0,$zero,12
    beq $t0,$zero,rect_space
    nop
    addiu $v0,$zero,36
rect_space:
    addu $at,$s2,$v0
    addiu $at,$at,4
    sltu $at,$at,$s3
    beq $at,$zero,fail
    nop
    lh $t4,6($a0)
    lhu $t5,4($a0)
    addu $t6,$t4,$t3
    sra $t4,$t4,1
    sra $t6,$t6,1
    bne $t4,$t6,visible
    nop
    beq $t3,$zero,visible
    nop
    addiu $t6,$t6,1
visible:
    sll $t7,$t4,16
    or $t8,$t7,$t5
    sw $t8,8($s2)
    bne $t0,$zero,sprite
    lui $at,0x03ff
    ori $at,$at,0xffff
    and $v1,$v1,$at
    lui $at,0x6000
    or $v1,$v1,$at
    sw $v1,4($s2)
    subu $t6,$t6,$t4
    sll $t6,$t6,16
    or $t6,$t6,$t2
    beq $zero,$zero,emit
    sw $t6,12($s2)
sprite:
    ori $at,$at,0xffff
    and $v1,$v1,$at
    lui $at,0x2c00
    or $v1,$v1,$at
    sw $v1,4($s2)
    addu $t8,$t5,$t2
    andi $t8,$t8,65535
    or $t7,$t7,$t8
    sw $t7,16($s2)
    sll $t6,$t6,16
    or $t5,$t5,$t6
    or $t8,$t8,$t6
    sw $t5,24($s2)
    sw $t8,32($s2)
    lw $t4,8($a0)
    sll $t5,$s7,16
    sw $t4,12($s2)
    andi $t6,$t4,0xff00
    addu $t7,$t4,$t2
    andi $t7,$t7,255
    or $t8,$t6,$t7
    or $t8,$t8,$t5
    sw $t8,20($s2)
    sll $t3,$t3,8
    addu $t6,$t6,$t3
    andi $t6,$t6,0xff00
    andi $t4,$t4,255
    or $t4,$t4,$t6
    or $t7,$t7,$t6
    sw $t4,28($s2)
    beq $zero,$zero,emit
    sw $t7,36($s2)
copy:
    addu $at,$a0,$a3
    sltu $at,$a1,$at
    bne $at,$zero,fail
    addu $at,$s2,$a3
    addiu $at,$at,4
    sltu $at,$at,$s3
    beq $at,$zero,fail
    or $v0,$a3,$zero
    or $t1,$zero,$zero
clone:
    addu $t2,$a0,$t1
    lw $t3,0($t2)
    addu $t2,$s2,$t1
    sw $t3,4($t2)
    addiu $t1,$t1,4
    bne $t1,$a3,clone
    sltiu $at,$a2,32
    bne $at,$zero,emit
    sltiu $at,$a2,96
    beq $at,$zero,state
    sltiu $at,$a2,64
    beq $at,$zero,line_end
    or $t1,$a3,$zero
    andi $at,$a2,4
    beq $at,$zero,vertices
    nop
    # tpage in the second UV, including the Gouraud color stride.
    addu $t3,$a0,$t0
    lhu $s7,10($t3)
    nop
    beq $zero,$zero,vertices
    andi $s7,$s7,511
line_end:
    andi $at,$a2,8
    beq $at,$zero,vertices
    nop
    addiu $t1,$t1,-4
vertices:
    addiu $t2,$zero,4
vertex:
    addu $t3,$a0,$t2
    lh $t4,2($t3)
    addu $t3,$s2,$t2
    sra $t4,$t4,1
    sh $t4,6($t3)
    addu $t2,$t2,$t0
    sltu $at,$t2,$t1
    bne $at,$zero,vertex
    nop
    beq $zero,$zero,emit
    nop
state:
    xori $at,$a2,225
    bne $at,$zero,clip
    nop
    beq $zero,$zero,emit
    andi $s7,$v1,511
clip:
    addiu $at,$a2,-227
    sltiu $at,$at,2
    beq $at,$zero,offset
    lui $t1,0xfff8
    ori $t1,$t1,1023
    and $t1,$v1,$t1
    srl $t2,$v1,11
    andi $t2,$t2,255
    sll $t2,$t2,10
    or $t2,$t2,$t1
    beq $zero,$zero,emit
    sw $t2,4($s2)
offset:
    xori $at,$a2,229
    bne $at,$zero,emit
    lui $t1,0xffc0
    ori $t1,$t1,2047
    and $t1,$v1,$t1
    sll $t2,$v1,10
    sra $t2,$t2,22
    andi $t2,$t2,2047
    sll $t2,$t2,11
    or $t2,$t2,$t1
    sw $t2,4($s2)
emit:
    # GP0 payload in bytes. Link to the next tag, reserving a terminator.
    addu $t1,$s2,$v0
    addiu $t1,$t1,4
    subu $t2,$t1,$t9
    sll $v0,$v0,22
    or $t2,$t2,$v0
    sw $t2,0($s2)
    or $s2,$t1,$zero
    beq $zero,$zero,command
    addu $a0,$a0,$a3
next:
    sll $t1,$fp,8
    lui $at,0x8000
    and $at,$at,$t1
    bne $at,$zero,finish
    srl $t1,$t1,8
    beq $zero,$zero,node
    or $s5,$t1,$t9
finish:
    lui $at,255
    ori $at,$at,65535
    sw $at,0($s2)
    j 0x8018b508
    or $s1,$s4,$zero
fail:
    j 0x8018b508
    or $s1,$zero,$zero
