ENTRY(boot)
SECTIONS { . = 0x801f4c10; .text : { *(.text*) } /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.comment) *(.got) } }
