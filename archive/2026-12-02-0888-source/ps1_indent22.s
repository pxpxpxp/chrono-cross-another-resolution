# R3000. v0 has just loaded the current byte in the jump delay slot.
# The regular draw path still jumps straight to 0x801d5950.
# At a blank the pen normally advances four. Check the saved return PC
# AND the Items loop's postincremented string ID before changing that.
.set noreorder
.set noat
    lw at,56(sp)
    lui v1,0x801e
    ori v1,v1,0x77d4
    bne at,v1,normal
    lw at,36(sp)
    addiu v1,zero,21
    bne at,v1,normal
    nop
    addiu s2,s2,-1
normal:
    j 0x801d5958
    addiu s2,s2,4
