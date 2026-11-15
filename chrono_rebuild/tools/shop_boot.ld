ENTRY(shop_boot0)
SECTIONS { . = 0x801e0558; .text : { *(.text*) } ASSERT(. <= 0x801e0800, "shop bootstrap exceeds owned sector padding") /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.comment) *(.got) } }
