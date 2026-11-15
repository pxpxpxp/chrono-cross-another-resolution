/* Owned shop overlay tail. Never called from interrupt context. */
.set noreorder
.section .text
.globl shop_boot0,shop_boot1,shop_boot2,shop_cleanup
shop_boot0:
 li $t9,0x801d3570
 b enter
 li $t8,0
shop_boot1:
 li $t9,0x801d66e8
 b enter
 li $t8,1
shop_boot2:
 li $t9,0x801d8844
 li $t8,2
enter:
 addiu $sp,$sp,-80
 sw $ra,28($sp)
 sw $gp,24($sp)
 sw $a0,20($sp)
 sw $a1,16($sp)
 sw $a2,48($sp)
 sw $a3,52($sp)
 sw $t9,40($sp)
 sw $t8,44($sp)
 lui $t0,0x8008
 lw $t0,-0x11b8($t0)
 li $t7,0x801a9000
 li $t8,0x801ad000
 li $t9,1024
scan:
 lw $t5,0($t0)
 lw $t6,4($t0)
 addiu $t9,$t9,-1
 beqz $t9,native
 nop
 srl $t4,$t6,21
 andi $t4,$t4,7
 bnez $t4,previous
 nop
 addiu $t4,$t0,8
 sltu $t4,$t7,$t4
 bnez $t4,previous
 nop
 sltu $t4,$t5,$t8
 beqz $t4,allocate
 nop
previous:
 sll $t6,$t6,11
 srl $t6,$t6,9
 lui $t4,0x8000
 or $t6,$t6,$t4
 sltu $t4,$t6,$t0
 beqz $t4,native
 move $t0,$t6
 b scan
 nop
allocate:
 li $a0,0x4000
 jal 0x8003d070
 move $a1,$t7
 beqz $v0,native
 nop
 sw $v0,36($sp)
 jal 0x80044ee0
 move $a0,$zero
 lui $t0,0x8008
 lw $t1,0x7878($t0)
 nop
 sw $t1,32($sp)
 jal 0x8004582c
 li $a0,9
 jal 0x80044924
 li $a0,6024
 li $t0,0x3f00
 bne $v0,$t0,failed
 nop
 li $a0,0x801acf20
 li $t1,6024
 sw $t1,0($a0)
 lw $t0,36($sp)
 sw $zero,8($a0)
 sw $t0,4($a0)
 sw $zero,12($a0)
 jal 0x80046698
 move $a1,$zero
 bltz $v0,failed
 nop
 jal 0x80044ee0
 move $a0,$zero
 bnez $v0,uncertain
 nop
 lw $a0,32($sp)
 nop
 jal 0x8004582c
 nop
 li $t1,0x44
 jal 0xa0
 nop
 lw $a0,44($sp)
 nop
 jal SHOP_INSTALL
 nop
 beqz $v0,failed
 nop
 b native
 nop
failed:
 lw $a0,36($sp)
 nop
 jal 0x8003d504
 nop
uncertain:
 # Retain a potentially active CD destination on uncertain transfer failure.
 lw $a0,32($sp)
 nop
 jal 0x8004582c
 nop
native:
 lw $t9,40($sp)
 lw $a3,52($sp)
 lw $a2,48($sp)
 lw $a1,16($sp)
 lw $a0,20($sp)
 lw $gp,24($sp)
 lw $ra,28($sp)
 jr $t9
 addiu $sp,$sp,80
shop_cleanup:
 addiu $sp,$sp,-48
 sw $ra,28($sp)
 sw $gp,24($sp)
 sw $a0,20($sp)
 sw $a1,16($sp)
 sw $a2,32($sp)
 sw $a3,36($sp)
 jal SHOP_RELEASE
 nop
 li $a0,0x801a9000
 jal 0x8003d504
 nop
 lw $a3,36($sp)
 lw $a2,32($sp)
 lw $a1,16($sp)
 lw $a0,20($sp)
 lw $gp,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,48
 j 0x8003ccb0
 nop
