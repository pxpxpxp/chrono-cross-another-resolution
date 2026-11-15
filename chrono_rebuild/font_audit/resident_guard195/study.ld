OUTPUT_ARCH(mips)
ENTRY(compact_startup)
SECTIONS { . = 0x80010008; .text 0x80010008 : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.MIPS.abiflags) *(.reginfo) *(.pdr) *(.comment) *(.gnu.attributes) } }
ASSERT(SIZEOF(.text)==172,"exact original CRT172byte extent")
ASSERT(guarded_gp1==0x80010084,"guard exact owned tail")
