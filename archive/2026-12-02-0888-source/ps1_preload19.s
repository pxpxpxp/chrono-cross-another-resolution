# PS1 US, R18 resident EXE. Delay slots are explicit. No new code cave.
.org 0x80044ee0
# Poll once for nonzero a0. Zero waits, then polls once more.

 addiu sp,sp,-24
 sw ra,20(sp)
 bne a0,zero,poll
 sw a0,24(sp)
wait:
 jal 0x80044dd4
 nop
 bgtz v0,wait
 nop
poll:
 jal 0x80044dd4
 nop
 # Only the boot overlay at 800aa464 ignores the result and can queue here.
 lw ra,20(sp)
 lui t0,0x800a
 ori t0,t0,0xa46c
 bne ra,t0,done
 addiu sp,sp,24
 # Same 2 MiB mirror test as the existing title installer.
 lui t0,0xa044
 lw t1,0x4894(t0)
 lui t2,0x4343
 ori t2,t2,0x324d
 beq t1,t2,done
 lui t0,0x8004
 lw t1,0x4898(t0)
 lui t2,0xa05f
 bne t1,zero,done
 addiu a0,zero,5113
 # Invalidate the final prefix word, even on a warm boot.
 sw zero,-4(t2)
 lui a1,0x8048
 lui a2,0x17
 ori a2,a2,0  # explicit low half of the transfer size
 j 0x80045e78
 addu a3,zero,zero
done:
 jr ra
 addu v1,v0,zero
read:
 j 0x80045ccc
 addu a3,zero,zero

.org 0x80045e78
# Raw sector reader. Preserve busy check, original arguments,
# native drain and completion calls, RA and four argument home words.

 addiu sp,sp,-24
 sw ra,20(sp)
 sw a0,24(sp)
 sw a1,28(sp)
 lui t0,0x8008
 lw v0,0x7958(t0)
 sw a2,32(sp)
 bne v0,zero,restore
 sw a3,36(sp)
 jal 0x80044ee0
 addu a0,zero,zero
 lw a0,24(sp)
 lw a1,32(sp)
 lw a2,28(sp)
 jal 0x80045ccc
 addu a3,zero,zero
 lw a1,28(sp)
 lw a2,36(sp)
 jal 0x8004600c
 addu a0,zero,zero
restore:
 lw ra,20(sp)
 addu v1,v0,zero
 jr ra
 addiu sp,sp,24

# 80045ed8. Only the verified 923-sector cache request can consume the prefix.
# Last prefix word is read uncached. A mismatch uses the original full range.
resume:

 bne a0,t0,read
 ori t1,t1,0xd800
 bne a1,t1,read
 lui t0,0x8048
 bne a2,t0,read
 lui t0,0xa05f
 lw t1,-4(t0)
 lui t2,0xa6a3
 ori t2,t2,0xa6c8
 bne t1,t2,read
 lui t0,0x17
 addiu a0,a0,736
 subu a1,a1,t0
 j 0x80044f64
 addu a2,a2,t0

.org 0x80045fc0
# File reader still sees the original ID, base and callback.
 addiu t0,zero,5113
 jal 0x80045ed8
 lui t1,0x1c
