/* SOURCE-ONLY: replaces EXACT172byte CRT region10008..100b3.
 * Startup/guard semantic tests and all-entrypoint review required before use.
 */
.set noreorder
.set noat
.text
.globl compact_startup
compact_startup:
 lui $v0,0x8007
 addiu $v0,$v0,-0x31d8
 lui $v1,0x8009
 addiu $v1,$v1,-0x1b7c
1:sw $zero,0($v0)
 bne $v0,$v1,1b
 addiu $v0,$v0,4
 lui $a0,0x8001
 lw $v0,0xb8($a0)
 lui $t0,0x8000
 or $sp,$v0,$t0
 lui $a0,9
 addiu $a0,$a0,-0x1b78
 lui $v1,0x8007
 lw $v1,-0x5278($v1)
 subu $a1,$v0,$a0
 subu $a1,$a1,$v1
 or $a0,$a0,$t0
 lui $at,0x8007
 sw $ra,-0x31d8($at)
 lui $gp,0x8007
 addiu $gp,$gp,-0x31e4
 move $fp,$sp
 jal 0x800228d4
 addi $a0,$a0,4
 lui $ra,0x8007
 lw $ra,-0x31d8($ra)
 nop
 jal 0x8001a6b0
 nop
 break 0,1
.globl guarded_gp1
 guarded_gp1:
 srl $v0,$a0,24
 addiu $at,$zero,8
 bne $v0,$at,2f
 addiu $v1,$zero,-37
 and $a0,$a0,$v1
2:lui $v1,0x8006
 lw $v1,0x3ee8($v1)
 lui $at,0x8007
 sw $a0,0($v1)
 addu $at,$at,$v0
 jr $ra
 sb $a0,-0x3148($at)
