# Enter after .888's GPU drain and scratch acquisition.
# s5 = ordering table, s4 = owned bank, s3 = exclusive end.
# Keep the native texture, palette, horizontal coordinates and packet order.
.set noreorder
.set noat
    # ra was saved by the outer routine. Retain the source for one bounded
    # retry without the optional second sample if the packet bank fills.
    or $ra,$s5,$zero
    addiu $s1,$zero,1
restart:
    or $s2,$s4,$zero
    or $s7,$zero,$zero
    lui $t9,0x8000
    lui $s0,0x8020
    sltu $at,$s4,$t9
    bne $at,$zero,fail
    sltu $at,$s0,$s3
    bne $at,$zero,fail
    andi $at,$s4,3
    bne $at,$zero,fail
    addiu $s6,$zero,4096
node:
    beq $s6,$zero,fail
    addiu $s6,$s6,-1
    andi $at,$s5,3
    bne $at,$zero,fail
    sltu $at,$s5,$t9
    bne $at,$zero,fail
    sltu $at,$s5,$s0
    beq $at,$zero,fail
    addiu $a0,$s5,4
    lw $fp,0($s5)
    sltu $t1,$s5,$s3
    srl $a1,$fp,24
    sll $a1,$a1,2
    addu $a1,$a0,$a1
    sltu $at,$s0,$a1
    bne $at,$zero,fail
    sltu $at,$s4,$a1
    and $at,$at,$t1
    bne $at,$zero,fail
    nop
command:
    beq $a0,$a1,next
    sll $t1,$fp,8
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
control:
    xori $at,$a2,2
    bne $at,$zero,copy
    addiu $a3,$zero,4
    beq $zero,$zero,copy
    addiu $a3,$zero,12
line:
    andi $t0,$a2,16
    srl $t0,$t0,2
    addiu $t0,$t0,4
    addiu $a3,$t0,8
    andi $at,$a2,8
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
    addu $t5,$a3,$t0
    and $t4,$t4,$t1
    beq $t4,$t2,copy
    addiu $a3,$a3,4
    beq $zero,$zero,polyline
    or $a3,$t5,$zero
rectangle:
    andi $t0,$a2,4
    andi $t1,$a2,24
    bne $t1,$zero,rect_size
    addiu $a3,$t0,8
    addiu $a3,$t0,12
rect_size:
    addu $t4,$a0,$a3
    sltu $at,$a1,$t4
    bne $at,$zero,fail
    addiu $v0,$zero,16
    beq $t0,$zero,rect_space
    addiu $t2,$t1,-8
    addiu $v0,$zero,40
rect_space:
    addu $at,$s2,$v0
    sltu $at,$at,$s3
    beq $at,$zero,capacity
    sltiu $at,$t2,1
    addu $t2,$t2,$at
    bne $t1,$zero,rect_y
    or $t3,$t2,$zero
    lhu $t2,-4($t4)
    lhu $t3,-2($t4)
rect_y:
    lh $t4,6($a0)
    lhu $t5,4($a0)
    addu $t6,$t4,$t3
    sra $t4,$t4,1
    sra $t6,$t6,1
    bne $t4,$t6,visible
    sll $t7,$t4,16
    sltu $at,$zero,$t3
    addu $t6,$t6,$at
visible:
    or $t8,$t7,$t5
    sw $t8,8($s2)
    sll $v1,$v1,6
    bne $t0,$zero,sprite
    srl $v1,$v1,6
    lui $at,0x6000
    or $v1,$v1,$at
    sw $v1,4($s2)
    subu $t6,$t6,$t4
    sll $t6,$t6,16
    or $t6,$t6,$t2
    beq $zero,$zero,emit
    sw $t6,12($s2)
sprite:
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
    lw $t1,8($a0)
    sll $t5,$s7,16
    sw $t1,12($s2)
    andi $t6,$t1,0xff00
    addu $t7,$t1,$t2
    andi $t7,$t7,255
    or $t8,$t6,$t7
    or $t8,$t8,$t5
    sw $t8,20($s2)
    sll $t3,$t3,8
    addu $t6,$t6,$t3
    andi $t6,$t6,0xff00
    andi $t4,$t1,255
    or $t4,$t4,$t6
    or $t7,$t7,$t6
    sw $t4,28($s2)
    beq $zero,$zero,shade
    sw $t7,36($s2)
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
    addu $a3,$a3,$t0
copy:
    addu $at,$a0,$a3
    sltu $at,$a1,$at
    bne $at,$zero,fail
    addiu $v0,$a3,4
    addu $at,$s2,$v0
    sltu $at,$at,$s3
    beq $at,$zero,capacity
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
    addu $t3,$a0,$t0
    lhu $s7,10($t3)
    beq $zero,$zero,vertices
    andi $s7,$s7,511
line_end:
    andi $at,$a2,8
    srl $at,$at,1
    subu $t1,$t1,$at
vertices:
    addiu $t2,$s2,4
    addu $t1,$s2,$t1
vertex:
    lh $t4,6($t2)
    addu $t3,$t2,$t0
    sra $t4,$t4,1
    sh $t4,6($t2)
    sltu $at,$t3,$t1
    bne $at,$zero,vertex
    or $t2,$t3,$zero
    # A one-row axis-aligned panel rule can collapse to zero height.
    # Only restore opposite corners of genuine flat and textured rectangles.
    andi $at,$a2,0xf8
    xori $at,$at,0x28
    bne $at,$zero,emit
    addu $t2,$a0,$t0
    addu $t3,$t2,$t0
    addu $t4,$t3,$t0
    lw $t5,4($a0)
    lw $t6,4($t2)
    lw $t7,4($t3)
    lw $t8,4($t4)
    srl $at,$t5,16
    srl $t1,$t6,16
    bne $at,$t1,emit
    lui $t1,1
    addu $t5,$t5,$t1
    bne $t5,$t7,maybe_shade
    addu $t6,$t6,$t1
    bne $t6,$t8,emit
    andi $at,$at,1
    bne $at,$zero,emit
    sll $t2,$t0,1
    addu $t2,$t2,$s2
    lh $t5,10($t2)
    addu $t3,$t2,$t0
    addiu $t5,$t5,1
    sh $t5,10($t2)
    beq $zero,$zero,emit
    sh $t5,10($t3)
maybe_shade:
    xori $at,$a2,44
    bne $at,$zero,emit
    lw $t1,12($s2)
shade:
    # Opaque modulated FT4s only. Grid signs have two explicit colors.
    # Apply layout to both the regular and capacity-retry paths.
    lui $t0,0x34f6
    ori $t0,$t0,0x1158
    beq $t0,$t1,party_rule
    srl $t8,$t1,16
    xori $at,$t8,0x2c20
    beq $at,$zero,names
    andi $t7,$s7,0x19f
filter:
    # Leave mask/window cases untouched. Retry still uses the primary rows.
    sltiu $at,$s1,2
    beq $at,$zero,emit
    srl $at,$v1,24
    xori $at,$at,44
    bne $at,$zero,emit
    xori $at,$t7,8
    beq $at,$zero,text_check
    xori $at,$t8,0x2c20
    xori $at,$t7,10
    beq $at,$zero,text_check
    xori $at,$t8,0x2c28
    xori $at,$t7,12
    beq $at,$zero,text_check
    xori $at,$t8,0x1832
    xori $at,$t7,13
    bne $at,$zero,emit
    xori $at,$t8,0x3636
    bne $at,$zero,text_check
    xori $at,$t8,0x34f6
    xori $at,$a2,44
    bne $at,$zero,emit
    lui $t2,0x8019
    lw $t2,-8192($t2)
    addiu $t7,$zero,2
    beq $t2,$t7,grid_rgb
    xori $at,$t2,7
    bne $at,$zero,emit
grid_rgb:
    # t7=2 distinguishes this path from text (1) and art (0).
    lui $t2,0x2c90
    ori $t2,$t2,0x9090
    beq $t2,$v1,read_uv
    lui $t2,0x2c7a
    ori $t2,$t2,0x6aa5
    beq $t2,$v1,read_uv
    addiu $at,$zero,1
text_check:
    bne $at,$zero,emit
    sltiu $t7,$t7,12
    bne $t7,$zero,read_uv
    lui $at,0x2c80
    ori $at,$at,0x8080
    bne $at,$v1,emit
read_uv:
    lhu $t0,12($s2)
    lhu $t1,20($s2)
    lhu $t2,28($s2)
    lhu $t3,36($s2)
    subu $t4,$t1,$t0
    addiu $at,$t4,-1
    sltiu $at,$at,192
    beq $at,$zero,emit
    xor $at,$t0,$t1
    andi $at,$at,0xff00
    bne $at,$zero,emit
    subu $t5,$t2,$t0
    andi $at,$t5,255
    bne $at,$zero,emit
    addu $at,$t2,$t4
    bne $at,$t3,emit
    andi $at,$t2,0xff00
    xori $at,$at,0xff00
    beq $at,$zero,emit
    srl $t5,$t5,8
    addiu $at,$t5,-6
    sltiu $at,$at,15
    bne $at,$zero,check_shape
    xor $t8,$t4,$t5
    # Two short native punctuation cells, with exact UV and dimensions.
    beq $t7,$zero,emit
    xori $at,$t0,0x0e2c
    bne $t8,$zero,emit
    xori $t8,$t0,0x0a11
    beq $at,$zero,small
    xori $at,$t4,3
    bne $t8,$zero,emit
    xori $at,$t4,4
small:
    bne $at,$zero,emit
check_shape:
    lw $t0,8($s2)
    lw $t1,16($s2)
    lw $t2,24($s2)
    lw $t3,32($s2)
    addu $at,$t0,$t4
    bne $at,$t1,emit
    addu $at,$t2,$t4
    bne $at,$t3,emit
    subu $t6,$t2,$t0
    andi $at,$t6,65535
    bne $at,$zero,emit
    srl $t6,$t6,15
    subu $t6,$t6,$t5
    addiu $t6,$t6,1
    sltiu $at,$t6,3
    beq $at,$zero,emit
    # t6 marks an odd-height native cell. Verify the raw height as well.
    and $t6,$t7,$t5
    beq $t7,$zero,art
    sltiu $at,$a2,64
    beq $at,$zero,native
    lhu $t1,6($a0)
    lhu $t2,22($a0)
    xori $t8,$t7,2
    subu $t2,$t2,$t1
    andi $t2,$t2,65535
    bne $t2,$t5,emit
    addiu $t0,$t0,-100
    beq $t8,$zero,grid
    andi $t0,$t0,65535
native:
    # Both heights start on the second source row for the full draw.
    # Use the same primary for a tinted cell or the capacity fallback.
    beq $s1,$zero,single
    srl $t1,$v1,8
    xor $t1,$t1,$v1
    andi $at,$t1,65535
    bne $at,$zero,single
    andi $t8,$v1,255
    addiu $at,$t8,-1
    sltiu $at,$at,128
    beq $at,$zero,single
    addiu $t8,$t8,1
    # Half the neutral intensity, rounded up, across RGB.
    srl $t1,$t8,1
    sll $t2,$t1,8
    or $t1,$t1,$t2
    sll $t2,$t2,8
    or $t1,$t1,$t2
    lui $t2,0x2c00
    beq $zero,$zero,make_pair
    or $t8,$t1,$t2
art:
    beq $s1,$zero,emit
    lui $t8,0x2c4e
    ori $t8,$t8,0x4e4e
make_pair:
    addiu $at,$s2,80
    sltu $at,$at,$s3
    beq $at,$zero,capacity
    addiu $t0,$s2,40
    subu $t1,$t0,$t9
    lui $t2,0x0900
    or $t1,$t1,$t2
    sw $t1,0($s2)
    sw $v1,44($s2)
    sw $t8,4($s2)
    addiu $t2,$s2,8
duplicate:
    lw $t3,0($t2)
    lw $t4,4($t2)
    sw $t3,40($t2)
    addiu $t4,$t4,256
    addiu $t2,$t2,8
    bne $t2,$t0,duplicate
    sw $t4,36($t2)
    beq $t6,$zero,emit
    or $s2,$t0,$zero
    # An odd cell has one extra row in the underlay. Swap the bottom
    # UV endpoints and set the two XY endpoints independently.
    lw $t1,28($s2)
    lw $t2,36($s2)
    addiu $t3,$t1,-256
    addiu $t4,$t2,-256
    sw $t1,-12($s2)
    sw $t2,-4($s2)
    sw $t3,28($s2)
    sw $t4,36($s2)
odd_bottom:
    lhu $t2,10($s2)
    srl $t1,$t5,1
    addu $t2,$t2,$t1
    sh $t2,26($s2)
    beq $t6,$zero,emit
    sh $t2,34($s2)
    addiu $t2,$t2,1
    sh $t2,-14($s2)
    beq $zero,$zero,emit
    sh $t2,-6($s2)
single:
    # Only the inverted x1 cell on USFO. Use rows 0,2,...,14
    # by pulling the two bottom endpoints up instead of shifting the top.
    lw $t3,12($s2)
    lui $t8,0x2c20
    ori $t8,$t8,0x83b3
    bne $t3,$t8,advance
    addiu $t1,$s2,44
    lhu $t2,36($s2)
    addiu $t0,$s2,28
    xori $at,$t2,0x94c3
    beq $at,$zero,uv
    addiu $t8,$zero,-256
advance:
    addiu $t8,$zero,256
    addiu $t0,$s2,12
    sll $at,$t6,4
    subu $t1,$t1,$at
uv:
    lw $t2,0($t0)
    addiu $t0,$t0,8
    addu $t2,$t2,$t8
    bne $t0,$t1,uv
    sw $t2,-8($t0)
    bne $t6,$zero,odd_bottom
    or $t6,$zero,$zero
emit:
    # v0 includes the tag until emission. Link to the next tag, reserving a terminator.
    addu $t1,$s2,$v0
    addiu $v0,$v0,-4
    subu $t2,$t1,$t9
    sll $v0,$v0,22
    or $t2,$t2,$v0
    sw $t2,0($s2)
    or $s2,$t1,$zero
    beq $zero,$zero,command
    addu $a0,$a0,$a3

state:
    # Keep E2 and E6 state across packed and separate drawing commands.
    xori $at,$a2,230
    bne $at,$zero,window
    andi $t1,$v1,2
    andi $s1,$s1,5
    beq $zero,$zero,emit
    or $s1,$s1,$t1
window:
    xori $at,$a2,226
    bne $at,$zero,page
    andi $t1,$v1,1023
    sltu $t1,$zero,$t1
    sll $t1,$t1,2
    andi $s1,$s1,3
    beq $zero,$zero,emit
    or $s1,$s1,$t1
page:
    xori $at,$a2,225
    bne $at,$zero,clip
    addiu $at,$a2,-227
    beq $zero,$zero,emit
    andi $s7,$v1,511
clip:
    sltiu $at,$at,2
    beq $at,$zero,offset
    lui $t1,0xfff8
    ori $t1,$t1,1023
    and $t1,$v1,$t1
    srl $t2,$v1,11
    andi $t2,$t2,255
    sll $t2,$t2,10
    beq $zero,$zero,store_state
    or $t2,$t2,$t1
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
store_state:
    beq $zero,$zero,emit
    sw $t2,4($s2)
next:
    and $at,$t9,$t1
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
capacity:
    andi $at,$s1,1
    beq $at,$zero,fail
    or $s5,$ra,$zero
    beq $zero,$zero,restart
    or $s1,$zero,$zero

fail:
    j 0x8018b508
    or $s1,$zero,$zero
grid:
    # t0 holds X minus 100. Check the raw bottom edge and slot bounds.
    # Keep the native UV height, lifting the top to fit the 12-row slot.
    lhu $t3,30($a0)
    sltiu $at,$t0,92
    beq $at,$zero,emit
    addu $t2,$t1,$t5
    bne $t2,$t3,emit
    addiu $at,$t1,-160
    sltiu $at,$at,245
    beq $at,$zero,emit
    addiu $at,$t4,-5
    sltiu $at,$at,5
    beq $at,$zero,emit
    addiu $at,$t5,-7
    sltiu $at,$at,6
    beq $at,$zero,emit
    addiu $t1,$t1,-7
    srl $t1,$t1,1
    sltiu $at,$t5,8
    addu $t1,$t1,$at
    addu $t2,$t1,$t5
    sh $t1,10($s2)
    sh $t1,18($s2)
    sh $t2,26($s2)
    beq $zero,$zero,emit
    sh $t2,34($s2)
