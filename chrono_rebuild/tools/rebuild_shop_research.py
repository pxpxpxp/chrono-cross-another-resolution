#!/usr/bin/env python3
"""Guarded private shop extension. No game bytes are distributed by this tool.
Native sector EDC/ECC uses libchdr/MAME cdrom.c (Aaron Giles, BSD-3-Clause).
"""
import argparse,ctypes,hashlib,json,struct,subprocess
from pathlib import Path
P=2048;S=2352;MASK=0x7fffff

def main():
 a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('module',type=Path);a.add_argument('bootstrap',type=Path);a.add_argument('output',type=Path);a.add_argument('--source-sha256',required=True);v=a.parse_args()
 assert not v.output.exists() and v.output.resolve() not in [p.resolve()for p in [v.source,v.module,v.bootstrap]]
 assert hashlib.file_digest(v.source.open('rb'),'sha256').hexdigest()==v.source_sha256
 mod=v.module.read_bytes();assert len(mod)==0x3f00
 elf=v.bootstrap.read_bytes();assert elf[:5]==b'\x7fELF\x01'
 shoff=struct.unpack_from('<I',elf,32)[0];esz,num,ix=struct.unpack_from('<HHH',elf,46);hs=[struct.unpack_from('<10I',elf,shoff+i*esz)for i in range(num)];h=hs[ix];names=elf[h[4]:h[4]+h[5]]
 h=next(h for h in hs if names[h[0]:].split(b'\0')[0]==b'.text');addr=h[3];boot=elf[h[4]:h[4]+h[5]];assert 0x801e0558<=addr and addr+len(boot)<=0x801e0800
 symbols={l.split()[2]:int(l.split()[0],16)for l in subprocess.check_output(['nm',str(v.bootstrap)],text=True).splitlines()if len(l.split())==3}
 lib=ctypes.CDLL('/tmp/chrono_ecc.so');lib.ecc_generate.argtypes=[ctypes.c_void_p];lib.ecc_verify.argtypes=[ctypes.c_void_p]
 lut=[]
 for i in range(256):
  x=i
  for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
  lut.append(x)
 def edc(d):
  x=0
  for b in d:x=(x>>8)^lut[(x^b)&255]
  return x
 def verify(s):
  assert len(s)==S and s[15]==2 and not(s[18]&0x20) and s[16:20]==s[20:24]
  assert struct.unpack_from('<I',s,2072)[0]==edc(s[16:2072]) and lib.ecc_verify((ctypes.c_ubyte*S).from_buffer(s))
 def repair(s):
  struct.pack_into('<I',s,2072,edc(s[16:2072]));lib.ecc_generate((ctypes.c_ubyte*S).from_buffer(s));verify(s);return s
 with v.source.open('rb') as f:
  total=v.source.stat().st_size//S;assert v.source.stat().st_size%S==0
  def sec(n):
   assert 0<=n<total;f.seek(n*S);return bytearray(f.read(S))
  table=bytearray().join(sec(n)[24:2072]for n in range(24,37));original_table=bytes(table);w=struct.unpack_from('<6200I',table)
  assert w[226]==0x5500162f and w[227]&MASK==5707,'Shop revision/extent changed'
  start=5679;overlay=bytearray().join(sec(n)[24:2072]for n in range(start,5707))
  assert len(overlay)==0xe000 and not any(overlay[0xdd58:]),'Shop padding occupied'
  for off,expected,name in [(0x3ec,0x0c074d5c,'shop_boot0'),(0x804,0x0c0759ba,'shop_boot1'),(0xc1c,0x0c076211,'shop_boot2')]:
   assert struct.unpack_from('<II',overlay,off)==(expected,0x02602021)
   struct.pack_into('<I',overlay,off,0x0c000000|((symbols[name]>>2)&0x3ffffff))
  off=addr-0x801d2800;overlay[off:off+len(boot)]=boot
  # Increase logical allocation into previously verified sector padding, no shifts.
  struct.pack_into('<I',table,226*4,start)
  assert w[6060]&MASK==313062 and w[6061]&0x800000 and all(x==0 for x in w[6062:])
  root=6061;module_lba=w[root]&MASK;count=8;assert module_lba+count<total
  for n in range(module_lba,module_lba+count):assert not any(sec(n)[24:2072]),'New module extent occupied'
  struct.pack_into('<I',table,root*4,module_lba|(32<<24)) #16384-16128=256 bytes padding
  struct.pack_into('<I',table,(root+1)*4,0x800000|(module_lba+count))
  edits={}
  def payload(n,p):
   assert len(p)==P;s=sec(n);verify(s);s[24:2072]=p;edits[n]=repair(s)
  for i in range(28):
   p=overlay[i*P:(i+1)*P]
   if p!=sec(start+i)[24:2072]:payload(start+i,p)
  for i in range(13):
   if table[i*P:(i+1)*P]!=original_table[i*P:(i+1)*P]:payload(24+i,table[i*P:(i+1)*P])
  padded=mod+bytes(256)
  for i in range(count):payload(module_lba+i,padded[i*P:(i+1)*P])
  with v.output.open('xb')as out:
   for n in range(total):out.write(edits[n]if n in edits else sec(n))
  report={'source_sha256':v.source_sha256,'output_sha256':hashlib.file_digest(v.output.open('rb'),'sha256').hexdigest(),'module_sha256':hashlib.sha256(mod).hexdigest(),'bootstrap_sha256':hashlib.sha256(boot).hexdigest(),'shop_root':226,'shop_old_logical_size':56664,'shop_new_logical_size':57344,'module_root':6061,'group9_local_id':6024,'module_lba':module_lba,'module_base':'0x801a9000','bootstrap_symbols':symbols,'modified_sectors':sorted(edits),'moved_sectors':0,'edc_ecc_verified':True,'status':'private research, not release validated'}
  v.output.with_suffix('.metadata.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
