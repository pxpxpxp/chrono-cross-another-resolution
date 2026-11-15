ENTRY(cc_draw)
SECTIONS { . = 0x8018a200; .entry : { *(.text.entry) } .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.sdata*) } .bss : { *(.bss*) *(.sbss*) *(COMMON) } ASSERT(. <= 0x8018e100, "module overlaps reserved diagnostics/list") /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.comment) } }
