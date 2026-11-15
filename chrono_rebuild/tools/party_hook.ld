ENTRY(cc_draw)
SECTIONS { . = 0x80182000; .entry : { *(.text.entry) } .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.sdata*) } .bss : { *(.bss*) *(.sbss*) *(COMMON) } ASSERT(. <= 0x80185f00, "module overlaps reserved diagnostics/list") /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.comment) } }
