from pathlib import Path
import subprocess,os,struct,json,re,hashlib
r=Path(__file__).resolve().parent;out=Path('chrono_private/integration187');out.mkdir(exist_ok=True)
z='/tmp/chrono_zig/ziglang/zig';env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(r.parent/'aspect130/zigcache'))
f='-target mipsel-freestanding -march=mips1 -msoft-float -mno-check-zero-division -mno-abicalls -fno-pic -G0 -fno-sanitize=all -ffreestanding -fno-builtin -fno-unwind-tables -fno-asynchronous-unwind-tables -Os'.split()
def run(args):
 p=subprocess.run([z,'cc']+f+args,env=env,capture_output=True)
 if p.returncode:print(p.stderr.decode());p.check_returncode()
def syms(p):return {x.split()[2]:int(x.split()[0],16)for x in subprocess.check_output(['nm',str(p)],text=True).splitlines()if len(x.split())==3}
def sections(p):
 b=p.read_bytes();o=struct.unpack_from('<I',b,32)[0];sz,n=struct.unpack_from('<HH',b,46);return b,[struct.unpack_from('<10I',b,o+i*sz)for i in range(n)]
def image(p,base,size):
 b,hs=sections(p);v=bytearray(size)
 for h in hs:
  if h[2]&2:
   assert base<=h[3]<=h[3]+h[5]<=base+size
   if h[1]!=8:v[h[3]-base:h[3]-base+h[5]]=b[h[4]:h[4]+h[5]]
 return v
m=json.loads((r.parent/'items_helper187/manifest.json').read_text());helper=Path('chrono_private/helper187/helper.bin').read_bytes();assert hashlib.sha256(helper).hexdigest()==m['sha256']
defs=[f'-DHELPER_SIZE={m["bytes"]}',f'-DHELPER_ENTRY={m["entry"]}',f'-DHELPER_FNV32={m["checksum"]}']
run(['-g','-c',str(r/'party_hook.c'),'-DCC_DIAG=0x8018e100','-o',str(out/'main.o')]);run(['-g','-c',str(r/'status_text_runs_export.c'),'-o',str(out/'parser.o')])
baseargs=['-g','-nostdlib','-Wl,-T,'+str(r/'party_hook.ld')+',-e,cc_draw,--no-gc-sections',str(out/'main.o'),str(out/'parser.o')]
run(baseargs+['-o',str(out/'pre.elf')]);old=syms(Path('chrono_private/party128.elf'));pre=syms(out/'pre.elf')
s=(r/'guarded_installer.S').read_text()
# Every historical literal referring to a named main symbol or J/JAL is rebuilt.
replaced=[]
def replace(match):
 val=int(match.group(1),16)
 for name,a in old.items():
  if name not in pre:continue
  for op in (None,0x08000000,0x0c000000):
   before=a if op is None else op|((a>>2)&0x3ffffff)
   if val==before:
    after=pre[name]if op is None else op|((pre[name]>>2)&0x3ffffff);replaced.append(name);return 'li $t1,'+hex(after)
 return match.group(0)
s=re.sub(r'li \$t1,(0x[0-9a-f]+)',replace,s);assert len(replaced)>=13
(r/'installer_generated.S').write_text(s)
run(defs+['-g','-c',str(r/'installer_generated.S'),'-o',str(out/'installer.o')]);run(baseargs+[str(out/'installer.o'),'-o',str(out/'main.elf')]);final=syms(out/'main.elf');assert all(final[n]==pre[n]for n in replaced)
main=image(out/'main.elf',0x8018a200,0x3f00);(out/'main.bin').write_bytes(main)
installer=final['install_hooks'];assert 0x8018a200<=installer<0x8018e100
bootdefs=defs+[f'-DINSTALLER_ADDR={installer}',f'-DMAIN_SUM={sum(main)}']
run(bootdefs+['-g','-nostdlib','-Wl,-T,'+str(r.parent/'items_helper_design131/guarded.ld')+',-e,boot,--no-gc-sections',str(r/'guarded_boot.S'),'-o',str(out/'boot.elf')])
bs=syms(out/'boot.elf');boot=image(out/'boot.elf',0x801f4c10,0x710);(out/'boot.bin').write_bytes(boot)
b,hs=sections(out/'main.elf');foot=max(h[3]+h[5]for h in hs if h[2]&2)-0x8018a200
for name in ['main.elf','boot.elf']:
 b,hs=sections(out/name)
 for h in hs:
  if h[2]&4:
   for j in range(h[4],h[4]+h[5],4):
    w=struct.unpack_from('<I',b,j)[0];assert not(w>>26==0 and w&63 in (48,49,50,51,52,54))
    if w>>26==0 and w&63 in (26,27):
     q=struct.unpack_from('<I',b,j-4)[0];assert q>>26==9 and q>>21&31==0 and q>>16&31==w>>16&31 and 0<(q&65535)<32768
report={'status':'isolated linked prototype, not runtime tested','main_bytes_occupied':foot,'main_remaining':16128-foot,'main_sha256':hashlib.sha256(main).hexdigest(),'main_sum':sum(main),'installer':hex(installer),'helper':m,'boot_sha256':hashlib.sha256(boot).hexdigest(),'boot_boundaries':{n:hex(bs[n])for n in ['prefix_end','cleanup_end','fallback_end']},'regenerated_hooks':replaced}
(r/'build_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
