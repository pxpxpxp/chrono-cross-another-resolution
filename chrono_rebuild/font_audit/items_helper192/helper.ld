OUTPUT_ARCH(mips)
ENTRY(helper_entry)
SECTIONS { . = 0x8018e220; .entry : { *(.text.entry) } .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } ASSERT(. <= 0x80198208,"helper allocation overflow") /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.comment) *(.note*) *(.pdr) *(.got) } }
