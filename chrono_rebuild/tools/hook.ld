ENTRY(cc_draw)
SECTIONS { . = 0x80170000; .entry : { *(.text.entry) } . = 0x80170080; .cleanup : { *(.text.cleanup) } .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.sdata*) } .bss : { *(.bss*) *(.sbss*) *(COMMON) } /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.comment) } }
