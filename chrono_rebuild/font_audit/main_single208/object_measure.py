exec(open(__file__.replace('object_measure.py','measure.py')).read().split('for name,src')[0])
for name,src in [('baseline',p.parent/'items_helper192'),('candidate',p/'linked')]:
 dst=p/(name+'.o');subprocess.run(['/tmp/chrono_zig/ziglang/zig','cc',*flags,'-w','-c',str(src/'helper.c'),'-o',str(dst)],env=env,check=True)
 b=dst.read_bytes();o=struct.unpack_from('<I',b,32)[0];sz,n,st=struct.unpack_from('<HHH',b,46);hs=[struct.unpack_from('<10I',b,o+i*sz)for i in range(n)];sh=hs[st];strings=b[sh[4]:sh[4]+sh[5]]
 sections=[(strings[h[0]:].split(b'\0')[0].decode(),h)for h in hs]
 addr=0x8018e220
 for prefix in ['.text.entry','.text','.rodata','.data','.bss']:
  for sec,h in sections:
   if sec.startswith(prefix) and (prefix=='.text.entry' or sec!='.text.entry'):
    a=max(h[8],1);addr=(addr+a-1)&~(a-1);addr+=h[5]
 print(name,'section-layout logical',(addr-0x8018e208+7)&~7,'end',hex(addr))
