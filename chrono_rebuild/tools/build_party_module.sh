#!/bin/sh
# Private research module build. Not a release patch.
set -eu
cd "$(dirname "$0")/../.."
export ZIG_GLOBAL_CACHE_DIR=/tmp/zigcache
Z=/tmp/chrono_zig/ziglang/zig
# Separately linked, allocator-owned variants only; not runtime relocation.
export CC_MODULE_BASE="${CC_MODULE_BASE:-0x80182000}"
python - <<'PYGEN'
import os,json
from pathlib import Path
base=int(os.environ['CC_MODULE_BASE'],0)
assert base in (0x80182000,0x80190000,0x8018a200), 'Unreviewed fixed-link base'
s=Path('chrono_rebuild/tools/party_hook.ld').read_text().replace('0x80182000',hex(base)).replace('0x80185f00',hex(base+0x3f00))
Path('/tmp/party_selected.ld').write_text(s)
Path('chrono_private/module_link_config.json').write_text(json.dumps({'module_base':hex(base),'owned_end':hex(base+0x4000),'diag':hex(base+0x3f00)},indent=2))
PYGEN
DIAG=$(python -c "import os;print(hex(int(os.environ['CC_MODULE_BASE'],0)+0x3f00))")
F="-target mipsel-freestanding -march=mips1 -msoft-float -mno-check-zero-division -mno-abicalls -fno-pic -G0 -fno-sanitize=all -ffreestanding -fno-builtin -fno-unwind-tables -fno-asynchronous-unwind-tables"
$Z cc $F -Os -c chrono_rebuild/tools/status_text_runs_export.c -o /tmp/status_text_runs.o
$Z cc $F -Os -g -nostdlib -DCC_DIAG=$DIAG -Wl,-T,/tmp/party_selected.ld,-e,cc_draw,--no-gc-sections ${CC_HOOK_SOURCE:-chrono_rebuild/tools/party_hook.c} /tmp/status_text_runs.o -o /tmp/chrono_hook.elf
# PS1 is MIPS-I. LLVM size optimization can otherwise emit MIPS-II TEQ
# division checks even for fixed nonzero divisors; reject trap instructions.
python - <<'PYCHECK'
from pathlib import Path
import struct
b=Path('/tmp/chrono_hook.elf').read_bytes();off=struct.unpack_from('<I',b,32)[0];esz,n,idx=struct.unpack_from('<HHH',b,46)
hs=[struct.unpack_from('<10I',b,off+i*esz) for i in range(n)]
for h in hs:
 if h[2]&4: # SHF_EXECINSTR only, not rodata constants
  for j in range(h[4],h[4]+h[5],4):
   w=struct.unpack_from('<I',b,j)[0]
   assert not (w>>26==0 and (w&63) in (48,49,50,51,52,54)), 'MIPS-II trap instruction in PS1 module'
   if w>>26==0 and (w&63) in (26,27):
    assert j>h[4], 'Unproved division at section entry'
    prev=struct.unpack_from('<I',b,j-4)[0];den=(w>>16)&31
    assert prev>>26==9 and ((prev>>21)&31)==0 and ((prev>>16)&31)==den and 0<(prev&65535)<32768, 'Division requires proven nonzero constant denominator'
print('MIPS-I trap-opcode and constant-divisor guards passed')
PYCHECK
$Z objcopy -O binary /tmp/chrono_hook.elf /tmp/chrono_hook.bin
cp /tmp/chrono_hook.bin /tmp/party_next.bin
python - <<'PY'
from pathlib import Path
import subprocess,os
b=Path('/tmp/party_next.bin').read_bytes();assert 0<len(b)<0x3f00
b=b.ljust(0x3f00,b'\0');Path('/tmp/party_next.bin').write_bytes(b)
base=int(os.environ['CC_MODULE_BASE'],0)
s=Path('chrono_rebuild/tools/party_module_boot.S').read_text()
for token,value in [('MODULE_BASE_ADDR',base),('MODULE_BASE_HI',base>>16),('MODULE_BASE_LO',base&65535),('MODULE_LIST_LO',(base+0x3f20)&65535),('MODULE_SCRATCH_HI',(base+0x3f08+0x8000)>>16),('MODULE_SCRATCH_LO',((base+0x3f08+0x8000)&65535)-0x8000)]:s=s.replace(token,hex(value))
s=s.replace('MODULE_SIZE',str(len(b))).replace('MODULE_SUM',str(sum(b)))
sym=subprocess.check_output(['nm','/tmp/chrono_hook.elf'],text=True)
# The first title-owned stage begins at801f4f10; runtime code must end before it.
a=next(l.split()[0] for l in sym.splitlines() if l.endswith(' cc_status_prepare'))
s=s.replace('STATUS_PREPARE','0x'+a)
for token,name,op in [('PUTDRAWENV_JAL','cc_putdrawenv',0x0c000000),('SAVELOAD_INIT','cc_saveload_init',0),('ELEMENT_PREP','cc_elements_prepare',0),('EQUIP_PREP','cc_equip_prepare',0),('ELEMENT_INIT','cc_elements_init',0),('EQUIP_INIT','cc_equip_init',0),('ITEM_INIT','cc_items_init',0),('ALLOCATE_DIRECT_JAL','cc_allocate_prepare',0x0c000000),('EQUIP_DIRECT_JAL','cc_equip_prepare',0x0c000000),('DIRECT_PREP_JAL','cc_status_prepare',0x0c000000),('MAIN_INIT','cc_main_init',0),('STATUS_PUBLISH_JUMP','cc_status_publish',0x08000000),('STATUS_SUBMIT_JAL','cc_status_submit',0x0c000000)]:
 addr=int(next(l.split()[0] for l in sym.splitlines() if l.endswith(' '+name)),16)
 value=addr if not op else op|((addr>>2)&0x3ffffff)
 s=s.replace(token,hex(value))
Path('/tmp/party_module_boot.S').write_text(s)
PY
/tmp/chrono_zig/ziglang/zig cc -target mipsel-freestanding -march=mips1 -msoft-float -mno-check-zero-division -mno-abicalls -fno-pic -nostdlib -Wl,-T,chrono_rebuild/tools/party_boot.ld,-e,boot /tmp/party_module_boot.S -o /tmp/party_module_boot.elf
python - <<'PY'
from pathlib import Path
import struct,subprocess
syms=subprocess.check_output(['nm','/tmp/party_module_boot.elf'],text=True)
fallback=int(next(l.split()[0] for l in syms.splitlines() if l.endswith(' fallback')),16)
assert fallback+8<=0x801f4f10, 'Bootstrap overlaps title-owned data'
b=Path('/tmp/party_module_boot.elf').read_bytes();off=struct.unpack_from('<I',b,32)[0];esz,n,idx=struct.unpack_from('<HHH',b,46)
hs=[struct.unpack_from('<10I',b,off+i*esz)for i in range(n)];h=hs[idx];names=b[h[4]:h[4]+h[5]]
for h in hs:
 if names[h[0]:].split(b'\0')[0]==b'.text':
  assert h[3]==0x801f4c10 and h[5]<=5016
  Path('/tmp/party_module_boot.bin').write_bytes(b[h[4]:h[4]+h[5]])
  print('bootstrap bytes',h[5])
PY
