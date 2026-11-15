/* Isolated template. No runtime/disc use. Requires generated pinned manifest.
   layout_probe.ld measures rejected sizes; guarded.ld enforces real ownership. */
#ifndef INSTALLER_ADDR
#error Generated manifest required
#endif
.set noreorder
.section .text
.globl boot
.globl prefix_end,cleanup_end,fallback_end
boot:
 addiu $sp,$sp,-64
 sw $ra,28($sp)
 sw $a0,24($sp)
 sw $gp,20($sp)
 lui $t0,0x801f
 lw $t1,0x5310($t0)
 nop
 addiu $t2,$t1,-1
 beqz $t2,native_fallback
 nop
 lui $t2,0x8018
 ori $t2,$t2,0xa200
 beq $t1,$t2,ready
 nop
 bnez $t1,fallback
 lui $t8,0x8019
 lui $t0,0x8008
 lw $t0,-0x11b8($t0)
 lui $t7,0x8018
 ori $t7,$t7,0xa200
 ori $t8,$t8,0x8208
 li $t9,1024
scan:
 lui $t4,0x8000
 subu $t3,$t0,$t4
 lui $t4,0x20
 addiu $t4,$t4,-8
 sltu $t3,$t4,$t3
 bnez $t3,fallback
 andi $t3,$t0,3
 bnez $t3,fallback
 nop
 lw $t5,0($t0)
 lw $t6,4($t0)
 addiu $t9,$t9,-1
 beqz $t9,fallback
 srl $t4,$t6,21
 andi $t4,$t4,7
 bnez $t4,previous
 nop
 # Free-block end must be aligned, ordered, and no later than RAM end.
 andi $t3,$t5,3
 bnez $t3,fallback
 addiu $t4,$t0,8
 sltu $t3,$t5,$t4
 bnez $t3,fallback
 lui $t4,0x8020
 sltu $t3,$t4,$t5
 bnez $t3,fallback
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
 li $a0,0x4000
 lui $a1,0x8018
 ori $a1,$a1,0xa200
 jal 0x8003d070
 nop
 beqz $v0,fallback
 lui $t0,0x8018
 ori $t0,$t0,0xa200
 bne $v0,$t0,fallback
 nop
 addiu $t1,$v0,0x4000
 move $t0,$v0
zero:
 sw $zero,0($t0)
 addiu $t0,$t0,4
 bne $t0,$t1,zero
 nop
 # Separate module is loaded via the game's own hidden-file API.
 sw $v0,16($sp)
 # Reserve the adjacent allocation before any other resource loads.
 li $a0,0xa000
 lui $a1,0x8018
 ori $a1,$a1,0xe208
 jal 0x8003d070
 nop
 beqz $v0,reserve_failed
 lui $t0,0x8018
 ori $t0,$t0,0xe208
 bne $v0,$t0,fallback
 li $t1,0xa000
 sw $v0,36($sp)
 move $t0,$v0
 addu $t1,$v0,$t1
zero_helper:
 sw $zero,0($t0)
 addiu $t0,$t0,4
 bne $t0,$t1,zero_helper
 nop
 jal 0x80011fb0
 move $a0,$zero
 jal 0x80044ee0
 move $a0,$zero
 bnez $v0,fallback
 nop
 lui $t0,0x8008
 lw $t1,0x7878($t0)
 nop
 sw $t1,32($sp)
 jal 0x8004582c
 li $a0,9
 jal 0x80044924
 li $a0,6023
 li $t0,16128
 bne $v0,$t0,load_failed
 nop
 jal 0x80044924
 li $a0,6025
 li $t0,HELPER_SIZE
 bne $v0,$t0,load_failed
 nop
 lw $t0,16($sp)
 # list stored in extension, separate from saved group/pointer stack slots
 lui $a0,0x8018
 ori $a0,$a0,0xe120
 li $t1,6023
 sw $t1,0($a0)
 sw $t0,4($a0)
 li $t1,6025
 sw $t1,8($a0)
 lw $t1,36($sp)
 sw $zero,16($a0)
 sw $zero,20($a0)
 sw $t1,12($a0)
 jal 0x80046698
 move $a1,$zero
 bltz $v0,load_uncertain
 nop
 jal 0x80044ee0
 move $a0,$zero
 bnez $v0,load_uncertain
 nop
 lw $t0,16($sp)
 li $t1,16128
 move $t2,$zero
checksum:
 lbu $t3,0($t0)
 addiu $t0,$t0,1
 addu $t2,$t2,$t3
 addiu $t1,$t1,-1
 bnez $t1,checksum
 nop
 li $t3,MAIN_SUM
 bne $t2,$t3,load_failed
 nop
 # Main checksum passed; helper validation delegated to verified installer.
 jal 0x8004582c
 lw $a0,32($sp)
 b flush
 nop
load_uncertain:
 # Do not free a possible active CD destination. Quarantine on read error.
 jal 0x8004582c
 lw $a0,32($sp)
 b fallback
 nop
reserve_failed:
 jal 0x8003d504
 lw $a0,16($sp)
 b fallback
 nop
load_failed:
 jal 0x8004582c
 lw $a0,32($sp)
free_owned:
 jal 0x8003d504
 lw $a0,36($sp)
 jal 0x8003d504
 lw $a0,16($sp)
 b fallback
 nop
flush:
 # Both loaded images must be validated before this point.
 li $t1,0x44
 jal 0xa0
 nop
 # Build manifest must pin installer within checksum-verified main image.
 jal INSTALLER_ADDR
 nop
 beqz $v0,free_owned
 nop
 lui $t0,0x801f
 lw $t1,16($sp)
 nop
 sw $t1,0x5310($t0)
ready:
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,64
 j 0x8018a200
 nop
fallback:
 b restore_native
 nop

prefix_end:
.org 0x600
cleanup:
 addiu $sp,$sp,-64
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
 jal 0x80011fb0
 move $a0,$zero
 jal 0x80044ee0
 move $a0,$zero
 bnez $v0,cleanup_quarantine
 nop
 lui $t0,0x8019
 lw $a0,-0x1ef8($t0)
 nop
 beqz $a0,freecode
 nop
 jal 0x8003d504
 nop
freecode:
 lui $a0,0x8018
 ori $a0,$a0,0xe208
 jal 0x8003d504
 nop
 lui $a0,0x8018
 ori $a0,$a0,0xa200
 jal 0x8003d504
 nop
 lui $t0,0x801f
 sw $zero,0x5310($t0)
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,64
 j 0x8003d504
 nop
cleanup_quarantine:
 # Restore original callback hook above, but preserve owned allocations.
 # Tail original overlay-free only after GPU drained; CD destinations remain owned.
 lw $gp,20($sp)
 lw $a0,24($sp)
 lw $ra,28($sp)
 addiu $sp,$sp,64
 j 0x8003d504
 nop
cleanup_end:
.org 0x6b8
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
 addiu $sp,$sp,64
 j 0x800125a4
 nop
fallback_end:
