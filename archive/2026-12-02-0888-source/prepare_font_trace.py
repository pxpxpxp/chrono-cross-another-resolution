"""Instrument a disposable, clean PCSX-ReARMed 73926073 source tree for PEOPS."""
import sys
from pathlib import Path

if sys.argv[1:] not in ([], ["--experimental8"]):
    sys.exit("Use no arguments for stock RAM or --experimental8 for the expanded test core")
p=Path('plugins/dfxvideo/gpulib_if.c')
s=p.read_text()
k='    primTableJ[cmd]((void *)list);'
assert s.count(k)==1 and "CC_AUDIT" not in s
p.write_text(s.replace(k,r'''
    const char *path=getenv("CC_AUDIT");
    if (path && strlen(path)<500) {
      static char prev[512];
      static FILE *fp;
      if (strcmp(prev,path)!=0) {
        if(fp) fclose(fp);
        snprintf(prev,sizeof(prev),"%s.vrm",path);
        fp=fopen(prev,"wb");
        if (!fp || fwrite(gpu.vram,2,1024*512,fp)!=1024*512) abort();
        fclose(fp);
        strcpy(prev,path); fp=fopen(prev,"w");
        if (!fp) abort();
      }
      fprintf(fp,"%s %03x",getenv("CC_FRAME"),lGPUstatusRet & 0x1ff);
      for(int ai=0;ai<=len;ai++) fprintf(fp," %08x",GETLE32(list+ai));
      fputc(10,fp);
    }
'''+k))
p=Path('libpcsxcore/psxmem.c')
s=p.read_text();k='void psxMemWrite32(psxRegisters *regs, u32 mem, u32 value) {'
assert s.count(k)==1
p.write_text(s.replace(k,"#undef fprintf\n"+k+'''
    if (value == 0x60ffffff && getenv("CC_AUDIT")) {
        static unsigned last = 0;
        if (last != regs->pc) {
            fprintf(stderr,"draw %s pc=%x ra=%x mem=%x\\n",getenv("CC_AUDIT"),regs->pc,regs->GPR.n.ra,mem);
            last=regs->pc;
        }
    }
'''))

if not sys.argv[1:]:
    sys.exit(0)

# Same experimental 8 MiB mapping used by the speed reel. No timing model.
import re
for name in ['libpcsxcore/psxmem.c','libpcsxcore/psxmem.h','libpcsxcore/psxbios.c','libpcsxcore/psxdma.h','libpcsxcore/psxdma.c','libpcsxcore/psxinterpreter.c','plugins/gpulib/gpu.c','frontend/libretro.c']:
 p=Path(name);a=p.read_text()
 if name.endswith('psxmem.c'):
  a=a.replace('0x00210000','0x00810000').replace('ptr + 0x200000;', 'ptr + 0x800000;').replace('ram, 0x200000,','ram + i, 0x200000,').replace('len = (0x200000 >>','len = (0x800000 >>')
 elif name.endswith('libretro.c'):
  a=a.replace('return 0x200000;', 'return 0x800000;').replace('0x5fe00000, 0, 0x200000','0x5f800000, 0, 0x800000')
 else:
  a=re.sub(r'0x1ffff([cf])(?![0-9a-fA-F])',r'0x7ffff\1',a)
  if name.endswith(('psxdma.h','psxbios.c')):a=re.sub(r'0x200000\b','0x800000',a)
  if name.endswith('psxbios.c'):a=a.replace('0xa01ffffc','0xa07ffffc')
 p.write_text(a)
