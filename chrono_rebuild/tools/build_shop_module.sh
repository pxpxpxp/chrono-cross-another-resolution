#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export ZIG_GLOBAL_CACHE_DIR=/tmp/zigcache
Z=/tmp/chrono_zig/ziglang/zig
F="-target mipsel-freestanding -march=mips1 -msoft-float -mno-abicalls -fno-pic -G0 -fno-sanitize=all -ffreestanding -fno-builtin -fno-unwind-tables -fno-asynchronous-unwind-tables"
$Z cc $F -Os -g -nostdlib -Wl,-T,chrono_rebuild/tools/shop/shop.ld,-e,shop_install chrono_rebuild/tools/shop/shop_renderer.c chrono_rebuild/tools/shop/shop_tick.S -o chrono_private/shop_module.elf
$Z objcopy -O binary chrono_private/shop_module.elf chrono_private/shop_module.bin
python - <<'PY'
from pathlib import Path
import subprocess
p=Path('chrono_private/shop_module.bin');b=p.read_bytes();assert 0<len(b)<=0x3f00;p.write_bytes(b.ljust(0x3f00,b'\0'))
sym={l.split()[2]:int(l.split()[0],16)for l in subprocess.check_output(['nm','chrono_private/shop_module.elf'],text=True).splitlines()if len(l.split())==3}
s=Path('chrono_rebuild/tools/shop_boot.S').read_text().replace('SHOP_INSTALL',hex(sym['shop_install'])).replace('SHOP_RELEASE',hex(sym['shop_release']))
Path('chrono_private/shop_boot.S').write_text(s)
PY
$Z cc $F -nostdlib -Wl,-T,chrono_rebuild/tools/shop_boot.ld,-e,shop_boot0 chrono_private/shop_boot.S -o chrono_private/shop_boot.elf
# Cleanup address is part of the module's guarded native hook table.
test "$(nm chrono_private/shop_boot.elf | awk '$3=="shop_cleanup" {print $1}')" = 801e073c
