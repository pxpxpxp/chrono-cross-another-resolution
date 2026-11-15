/* Isolated 128-hook-address snapshot. Regenerate hook constants from the final
   linked main image before integration. No deployment artifact. */
#if !defined(HELPER_SIZE) || !defined(HELPER_ENTRY) || !defined(HELPER_FNV32)
#error Pinned helper manifest required
#endif
#if HELPER_SIZE > 40960 || HELPER_SIZE < 16 || (HELPER_SIZE & 7) || HELPER_ENTRY < 16 || HELPER_ENTRY >= HELPER_SIZE || (HELPER_ENTRY & 3)
#error Invalid helper manifest
#endif
.set noreorder
.section .text
.globl install_hooks
install_hooks:
 addiu $sp,$sp,-24
 sw $ra,20($sp)
 # Loader has proved completed read and exact allocation ownership.
 lui $t0,0x8018
 ori $t0,$t0,0xe208
 lw $t2,0($t0)
 li $t3,0x49544831
 bne $t2,$t3,invalid
 lw $t2,4($t0)
 li $t3,1
 bne $t2,$t3,invalid
 lw $t2,8($t0)
 li $t3,HELPER_SIZE
 bne $t2,$t3,invalid
 lw $t2,12($t0)
 li $t3,HELPER_ENTRY
 bne $t2,$t3,invalid
 li $t1,HELPER_SIZE
 li $t2,0x811c9dc5
 li $t4,0x01000193
validate_sum:
 lbu $t3,0($t0)
 addiu $t0,$t0,1
 xor $t2,$t2,$t3
 multu $t2,$t4
 mflo $t2
 addiu $t1,$t1,-1
 bnez $t1,validate_sum
 nop
 li $t3,HELPER_FNV32
 bne $t2,$t3,invalid
 nop
 lui $t0,0x801f
 li $t1,0x8018a2e8
 sw $t1,0x3200($t0)
 li $t1,0x8018a2f4
 sw $t1,0x3204($t0)
 li $t1,0x8018a290
 sw $t1,0x3220($t0)
 li $t1,0x8018a2a0
 sw $t1,0x3224($t0)
 li $t1,0x8018c754
 sw $t1,0x3230($t0)
 li $t1,0x8018a2c0
 sw $t1,0x3228($t0)
 lui $t0,0x801e
 li $t1,0xc0628bd
 sw $t1,0x721c($t0)
 sw $t1,0x72ac($t0)
 li $t1,0xc0628b7
 sw $t1,0x51f8($t0)
 sw $t1,0x52a0($t0)
 lui $t0,0x801f
 li $t1,0x8018a2b0
 sw $t1,0x3218($t0)
 lui $t0,0x801d
 li $t1,0xc06326a
 sw $t1,0x3eb4($t0)
 li $t1,0x8062890
 sw $t1,0x3ed0($t0)
 sw $zero,0x3ed4($t0)
 li $t1,0xc063245
 sw $t1,0x3954($t0)
 sw $t1,0x3994($t0)
 lui $t0,0x801e
 li $t1,0xc0628b4
 sw $t1,-0x251c($t0)
 lui $t0,0x801f
 li $t1,0x8018a2d0
 sw $t1,0x31fc($t0)
 lui $t0,0x800b
 lui $t1,0x0c07
 ori $t1,$t1,0xd484
 sw $t1,-0x6afc($t0)
 li $t1,0x44
 jal 0xa0
 nop
 li $v0,1
 b finish
 nop
invalid:
 move $v0,$zero
finish:
 lw $ra,20($sp)
 addiu $sp,$sp,24
 jr $ra
 nop
