#!/bin/sh
set -eu
: "${ZIG:=/tmp/chrono_zig/ziglang/zig}"
export ZIG_GLOBAL_CACHE_DIR=/tmp/zigcache
cd "$(dirname "$0")/.."
"$ZIG" cc ${CFLAGS:-} -target mipsel-freestanding -march=mips1 -msoft-float -mno-abicalls -fno-pic -G0 ${OPT:--Os} -fno-sanitize=all -ffreestanding -fno-builtin -fno-unwind-tables -fno-asynchronous-unwind-tables -nostdlib -Wl,-T,${LINK_SCRIPT:-tools/hook.ld},-e,cc_draw,--no-gc-sections ${HOOK_SOURCE:-tools/game_hook.c} -o /tmp/chrono_hook.elf
"$ZIG" objcopy -O binary /tmp/chrono_hook.elf /tmp/chrono_hook.bin
