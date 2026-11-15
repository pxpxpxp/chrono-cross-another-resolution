.set noreorder
.section .text
.globl boot
boot:
 addiu $sp,$sp,-48
 sw $ra,28($sp)
 sw $a0,24($sp)
 sw $gp,20($sp)
 lui $t0,0x801f
 lw $t1,0x5310($t0)
 nop
 addiu $t2,$t1,-1
 beqz $t2,native_fallback
 nop
 bnez $t1,ready
 nop
 lui $t0,0x8008
 lw $t0,-0x11b8($t0)
 lui $t7,MODULE_BASE_HI
 ori $t7,$t7,MODULE_BASE_LO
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
 lui $a1,MODULE_BASE_HI
 ori $a1,$a1,MODULE_BASE_LO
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
 # Separate module is loaded via the game's own hidden-file API.
 sw $v0,16($sp)
 jal 0x80011fb0
 move $a0,$zero
 jal 0x80044ee0
 move $a0,$zero
 lui $t0,0x8008
 lw $t1,0x7878($t0)
 nop
 sw $t1,32($sp)
 jal 0x8004582c
 li $a0,9
 jal 0x80044924
 li $a0,6023
 li $t0,MODULE_SIZE
 bne $v0,$t0,load_failed
 nop
 li $t0,6023
 sw $t0,0($sp)
 lw $t0,16($sp)
 sw $zero,8($sp)
 sw $zero,4($sp)
 # list stored in extension, separate from saved group/pointer stack slots
 lui $a0,MODULE_BASE_HI
 ori $a0,$a0,MODULE_LIST_LO
 li $t1,6023
 sw $t1,0($a0)
 sw $t0,4($a0)
 sw $zero,8($a0)
 sw $zero,12($a0)
 jal 0x80046698
 move $a1,$zero
 bltz $v0,load_failed
 nop
 jal 0x80044ee0
 move $a0,$zero
 bnez $v0,load_uncertain
 nop
 lw $t0,16($sp)
 li $t1,MODULE_SIZE
 move $t2,$zero
checksum:
 lbu $t3,0($t0)
 addiu $t0,$t0,1
 addu $t2,$t2,$t3
 addiu $t1,$t1,-1
 bnez $t1,checksum
 nop
 li $t3,MODULE_SUM
 bne $t2,$t3,load_failed
 nop
 jal 0x8004582c
 lw $a0,32($sp)
 lui $t0,0x801f
 lw $t1,16($sp)
 nop
 sw $t1,0x5310($t0)
 b flush
 nop
load_uncertain:
 # Do not free a possible active CD destination. Quarantine on read error.
 jal 0x8004582c
 lw $a0,32($sp)
 b fallback
 nop
load_failed:
 jal 0x8004582c
 lw $a0,32($sp)
 jal 0x8003d504
 lw $a0,16($sp)
 b fallback
 nop
flush:
 lui $t0,0x801f
 li $t1,ELEMENT_PREP
 sw $t1,0x3200($t0)
 li $t1,EQUIP_PREP
 sw $t1,0x3204($t0)
 li $t1,ELEMENT_INIT
 sw $t1,0x3220($t0)
 li $t1,EQUIP_INIT
 sw $t1,0x3224($t0)
 li $t1,SAVELOAD_INIT
 sw $t1,0x3230($t0)
 li $t1,ITEM_INIT
 sw $t1,0x3228($t0)
 lui $t0,0x801e
 li $t1,EQUIP_DIRECT_JAL
 sw $t1,0x721c($t0)
 sw $t1,0x72ac($t0)
 li $t1,ALLOCATE_DIRECT_JAL
 sw $t1,0x51f8($t0)
 sw $t1,0x52a0($t0)
 lui $t0,0x801f
 li $t1,MAIN_INIT
 sw $t1,0x3218($t0)
 lui $t0,0x801d
 li $t1,PUTDRAWENV_JAL
 sw $t1,0x3eb4($t0)
 li $t1,STATUS_PUBLISH_JUMP
 sw $t1,0x3ed0($t0)
 sw $zero,0x3ed4($t0)
 li $t1,STATUS_SUBMIT_JAL
 sw $t1,0x3954($t0)
 sw $t1,0x3994($t0)
 lui $t0,0x801e
 li $t1,DIRECT_PREP_JAL
 sw $t1,-0x251c($t0)
 lui $t0,0x801f
 li $t1,STATUS_PREPARE
 sw $t1,0x31fc($t0)
 lui $t0,0x800b
 lui $t1,0x0c07
 ori $t1,$t1,0xd484
 sw $t1,-0x6afc($t0)
 li $t1,0x44
 jal 0xa0
 nop
ready:
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,48
 j MODULE_BASE_ADDR
 nop
fallback:
 b restore_native
 nop

.org 0x600
cleanup:
 addiu $sp,$sp,-48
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
 lui $t0,MODULE_SCRATCH_HI
 lw $a0,MODULE_SCRATCH_LO($t0)
 nop
 beqz $a0,freecode
 nop
 jal 0x8003d504
 nop
freecode:
 lui $a0,MODULE_BASE_HI
 ori $a0,$a0,MODULE_BASE_LO
 jal 0x8003d504
 nop
 lui $t0,0x801f
 sw $zero,0x5310($t0)
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,48
 j 0x8003d504
 nop
.org 0x680
restore_native:
 # Fixed reservation failed. Restore original menu initialization, never
 # overwrite the occupied native allocation. Sentinel1 disables retries.
 lui $t0,0x801e
 li $t1,0x241101c0
 sw $t1,-0x6b60($t0)
 li $t1,0x44
 jal 0xa0
 nop
 jal 0x801d9430
 nop
 lui $t0,0x801f
 li $t1,1
 sw $t1,0x5310($t0)
native_fallback:
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,48
 j 0x800125a4
 nop
.org 0x700
.word 0

.org 0x710
.space 16
