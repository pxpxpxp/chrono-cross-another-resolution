#!/bin/sh
# Private engineering build; not a distributable game patch.
set -eu
cd "$(dirname "$0")/../.."
export ZIG_GLOBAL_CACHE_DIR=/tmp/zigcache
OPT=-O0 LINK_SCRIPT=tools/party_hook.ld HOOK_SOURCE=tools/party_hook.c chrono_rebuild/tools/build_hook.sh
cp /tmp/chrono_hook.bin /tmp/party_next.bin
python chrono_rebuild/tools/lzss.py /tmp/party_next.bin /tmp/party_next.lzss
python chrono_rebuild/tools/prepare_party_boot.py
/tmp/chrono_zig/ziglang/zig cc -target mipsel-freestanding -march=mips1 -msoft-float -mno-abicalls -fno-pic -nostdlib -Wl,-T,chrono_rebuild/tools/party_boot.ld,-e,boot /tmp/party_next.S -o /tmp/party_next.elf
python chrono_rebuild/tools/prepare_party_boot.py --extract
