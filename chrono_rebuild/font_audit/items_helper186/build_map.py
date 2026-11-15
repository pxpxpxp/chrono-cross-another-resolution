from pathlib import Path
import os,subprocess,struct,json,hashlib,sys
r=Path(__file__).resolve().parent;out=Path('chrono_private/helper186');out.mkdir(exist_ok=True)
z='/tmp/chrono_zig/ziglang/zig';env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(r.parent/'aspect130/zigcache'))
f='-target mipsel-freestanding -march=mips1 -msoft-float -mno-check-zero-division -mno-abicalls -fno-pic -G0 -fno-sanitize=all -ffreestanding -fno-builtin -fno-unwind-tables -fno-asynchronous-unwind-tables -Oz -nostdlib'.split()
subprocess.run([z,'cc']+f+['-Wl,-T,'+str(r/'helper.ld')+',-e,helper_entry,--no-gc-sections,--print-map',str(r/'helper.c'),'-o',str(out/'helper.elf')],env=env,check=True)
b=(out/'helper.elf').read_bytes();o=struct.unpack_from('<I',b,32)[0];sz,n=struct.unpack_from('<HH',b,46);hs=[struct.unpack_from('<10I',b,o+i*sz)for i in range(n)]
for h in hs:
 if h[2]&4:
  for j in range(h[4],h[4]+h[5],4):
   w=struct.unpack_from('<I',b,j)[0];assert not(w>>26==0 and w&63 in (48,49,50,51,52,54))
   if w>>26==0 and w&63 in (26,27):
    prev=struct.unpack_from('<I',b,j-4)[0];den=w>>16&31
    assert prev>>26==9 and prev>>21&31==0 and prev>>16&31==den and 0<(prev&65535)<32768
start=0x8018e208;entry=struct.unpack_from('<I',b,24)[0];end=max(h[3]+h[5]for h in hs if h[2]&2);length=(end-start+7)&~7
assert 16<=entry-start<length<=40960 and entry%4==0
image=bytearray(length);struct.pack_into('<4I',image,0,0x49544831,1,length,entry-start)
for h in hs:
 if h[2]&2 and h[1]!=8:image[h[3]-start:h[3]-start+h[5]]=b[h[4]:h[4]+h[5]]
(out/'helper.bin').write_bytes(image)
sys.path.insert(0,'chrono_rebuild/tools');from plan_items_helper186 import manifest
m=manifest(image);m.update(base=hex(start),status='linked helper prototype, no runtime ownership/load evidence',mips_guards=True)
(r/'manifest.json').write_text(json.dumps(m,indent=2));print(json.dumps(m,indent=2))
