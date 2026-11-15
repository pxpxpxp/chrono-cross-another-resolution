from pathlib import Path
import subprocess,os,struct
p=Path(__file__).resolve().parent
flags='-target mipsel-freestanding -march=mips1 -msoft-float -mno-check-zero-division -mno-abicalls -fno-pic -G0 -fno-sanitize=all -ffreestanding -fno-builtin -fno-unwind-tables -fno-asynchronous-unwind-tables -Oz -nostdlib'.split()
env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(p/'zigcache'))
for name,src in [('baseline',p.parent/'items_helper192'),('candidate',p/'linked')]:
 dst=p/(name+'.elf');r=subprocess.run(['/tmp/chrono_zig/ziglang/zig','cc',*flags,'-Wl,-T,'+str(src/'helper.ld')+',-e,helper_entry,--no-gc-sections',str(src/'helper.c'),'-o',str(dst)],env=env,capture_output=True,text=True)
 print(name,'returncode',r.returncode,r.stderr)
 if not r.returncode:
  b=dst.read_bytes();o=struct.unpack_from('<I',b,32)[0];sz,n=struct.unpack_from('<HH',b,46);hs=[struct.unpack_from('<10I',b,o+i*sz)for i in range(n)];length=(max(h[3]+h[5]for h in hs if h[2]&2)-0x8018e208+7)&~7;print('logical bytes',length)
