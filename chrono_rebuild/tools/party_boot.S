.set noreorder
.section .text
.globl boot
boot:
 addiu $sp,$sp,-32
 sw $ra,28($sp)
 sw $a0,24($sp)
 sw $gp,20($sp)
 lui $t0,0x801f
 lw $t1,0x4e90($t0)
 nop
 bnez $t1,ready
 nop
 lui $t0,0x8008
 lw $t0,-0x11b8($t0)
 lui $t7,0x8018
 ori $t7,$t7,0x2000
 addiu $t8,$t7,0x4000
 li $t9,1024
scan:
 lw $t5,0($t0)
 lw $t6,4($t0)
 addiu $t9,$t9,-1
 beqz $t9,fallback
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
 beqz $t4,fallback
 move $t0,$t6
 b scan
 nop
allocate:
 lui $a0,0
 ori $a0,$a0,0x4000
 lui $a1,0x8018
 ori $a1,$a1,0x2000
 jal 0x8003d070
 nop
 beqz $v0,fallback
 nop
 move $t0,$v0
 addiu $t1,$t0,0x4000
zero:
 sw $zero,0($t0)
 addiu $t0,$t0,4
 bne $t0,$t1,zero
 nop
 lui $t0,0x801f
 sw $v0,0x4e90($t0)
 lui $t0,0x801f
 ori $t0,$t0,0x4e98
 move $t1,$v0
 lui $t2,0x8018
 ori $t2,$t2,HOOK_END
flags:
 lbu $t3,0($t0)
 addiu $t0,$t0,1
 li $t4,8
item:
 andi $t5,$t3,1
 beqz $t5,match
 srl $t3,$t3,1
 lbu $t5,0($t0)
 addiu $t0,$t0,1
 sb $t5,0($t1)
 b next
 addiu $t1,$t1,1
match:
 lbu $t5,0($t0)
 lbu $t6,1($t0)
 addiu $t0,$t0,2
 sll $t6,$t6,8
 or $t5,$t5,$t6
 andi $t6,$t5,4095
 addiu $t6,$t6,1
 subu $t6,$t1,$t6
 srl $t5,$t5,12
 addiu $t5,$t5,3
 li $t7,18
 bne $t5,$t7,copy
 nop
 lbu $t7,0($t0)
 addiu $t0,$t0,1
 addu $t5,$t5,$t7
copy:
 lbu $t7,0($t6)
 addiu $t6,$t6,1
 sb $t7,0($t1)
 addiu $t1,$t1,1
 addiu $t5,$t5,-1
 bnez $t5,copy
 nop
next:
 beq $t1,$t2,flush
 addiu $t4,$t4,-1
 bnez $t4,item
 nop
 b flags
 nop
flush:
 lui $t0,0x800b
 lui $t1,0x0c07
 ori $t1,$t1,0xd380
 sw $t1,-0x6afc($t0)
 li $t1,0x44
 jal 0xa0
 nop
ready:
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,32
 j 0x80182000
 nop
fallback:
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,32
 j 0x800125a4
 nop

.org 0x1f0
cleanup:
 addiu $sp,$sp,-32
 sw $ra,28($sp)
 sw $a0,24($sp)
 sw $gp,20($sp)
 lui $t0,0x800b
 lui $t1,0x0c00
 ori $t1,$t1,0xf541
 sw $t1,-0x6afc($t0)
 li $t1,0x44
 jal 0xa0
 nop
 lui $t0,0x8018
 lw $a0,0x5f08($t0)
 nop
 beqz $a0,freecode
 nop
 jal 0x8003d504
 nop
freecode:
 lui $a0,0x8018
 ori $a0,$a0,0x2000
 jal 0x8003d504
 nop
 lui $t0,0x801f
 sw $zero,0x4e90($t0)
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,32
 j 0x8003d504
 nop
.org 0x280
.word 0
