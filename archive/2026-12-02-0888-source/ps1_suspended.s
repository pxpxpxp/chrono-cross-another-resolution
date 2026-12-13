# Enter after R15's GPU drain and source scan. Preserve the old menu
# whitelist (0x1b0000) and the bounds of the sole suspended bank.
    lui $t0,0x801f
    lw $t0,0x4110($t0)
    beq $s5,$zero,reject
    addiu $t0,$t0,-16
    sltiu $at,$t0,5
    beq $at,$zero,reject
    xori $at,$t0,2
    beq $at,$zero,reject
    lui $s4,0x8019
    ori $s4,$s4,0x4200
    j 0x8018aa00
    addiu $s3,$s4,0x7a30
reject:
    j 0x8018b508
    or $s1,$zero,$zero

# end hook
# For Elements > Use only, keep the tiled backdrop on the outgoing
# buffer at the penultimate fade step. Faster conversion adds an extra
# draw at this step. Leave the final clear, UI, and source OT untouched.
    lui $t0,0x8019
    ori $t0,$t0,0x4200
    bne $s4,$t0,done
    lui $t1,0x801f
    lw $t1,0x4110($t1)
    addiu $at,$zero,17
    bne $t1,$at,done
    lui $t1,0x2c08
    ori $t1,$t1,0x0808
    lui $t2,0x3038
    ori $t2,$t2,0x8000
    lui $t3,0x2c80
    ori $t3,$t3,0x8080
    addiu $t4,$s4,64
seek:
    addiu $at,$t0,2240
    sltu $at,$s2,$at
    bne $at,$zero,done
    nop
    lw $t5,4($t0)
    nop
    beq $t5,$t1,tiles
    addiu $t6,$t0,2240
    addiu $t0,$t0,8
    bne $t0,$t4,seek
    nop
    beq $zero,$zero,done
    nop
tiles:
    or $t4,$t0,$zero
verify:
    lw $t5,4($t0)
    lw $t7,12($t0)
    bne $t5,$t1,done
    lw $t5,0($t0)
    bne $t7,$t2,done
    srl $t5,$t5,24
    xori $at,$t5,9
    bne $at,$zero,done
    addiu $t0,$t0,40
    bne $t0,$t6,verify
    nop
hold:
    sw $t3,4($t4)
    addiu $t4,$t4,40
    bne $t4,$t6,hold
    nop
done:
    j 0x8018b508
    or $s1,$s4,$zero
