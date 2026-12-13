# The R3 positional Equipment lift is now handled at the two menu callers.
# The party underline still branches to the shared R12 party_rule.
bars:
    # t8 contains CLUT, t7 contains masked page. Only a variable-size
    # modulated sprite may read a size word at +12.
    xori $at,$a2,0x64
    bne $at,$zero,emit
    xori $at,$t7,13
    bne $at,$zero,emit
    ori $t0,$zero,0xb0f0
    andi $at,$t1,65535
    bne $at,$t0,emit
    sltiu $at,$s1,2
    beq $at,$zero,emit
    lw $t2,12($a0)
    lui $t3,3
    ori $t3,$t3,5
    bne $t2,$t3,emit
    lhu $t2,6($a0)
    lui $t3,0x2c80
    ori $t3,$t3,0x8080
    bne $v1,$t3,emit
    andi $at,$t2,1
    bne $at,$zero,emit
    addiu $t1,$t1,256
    # A 5x3 cell at even Y is just one row high on screen. Start on
    # its colored middle texel row. The two-row route keeps both UVs.
    sw $t1,12($s2)
    addiu $t1,$t1,5
    andi $t1,$t1,65535
    sll $t2,$s7,16
    or $t1,$t1,$t2
    beq $zero,$zero,emit
    sw $t1,20($s2)
