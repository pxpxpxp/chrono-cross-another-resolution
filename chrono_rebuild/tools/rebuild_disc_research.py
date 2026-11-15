#!/usr/bin/env python3
"""Private research disc rebuild, not a release patch. Never overwrites source.
ECC provided by libchdr/MAME cdrom.c (Aaron Giles, BSD-3-Clause), built separately.
"""
import ctypes,hashlib,struct,sys,json
from pathlib import Path
SRC_SHA='01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da'
a,hook,out=map(Path,sys.argv[1:]);assert not out.exists() and a.resolve()!=out.resolve()
assert hashlib.file_digest(a.open('rb'),'sha256').hexdigest()==SRC_SHA
blob=hook.read_bytes();assert len(blob)<0x3800
lib=ctypes.CDLL('/tmp/chrono_ecc.so');lib.ecc_generate.argtypes=[ctypes.c_void_p];lib.ecc_verify.argtypes=[ctypes.c_void_p]
lut=[]
for i in range(256):
 x=i
 for j in range(8):x=(x>>1)^ (0xd8018001 if x&1 else 0)
 lut.append(x)
def edc(d):
 x=0
 for b in d:x=(x>>8)^lut[(x^b)&255]
 return x
def fix(s):
 assert s[15]==2 and not s[18]&0x20
 struct.pack_into('<I',s,2072,edc(s[16:2072]));buf=(ctypes.c_ubyte*2352).from_buffer(s);lib.ecc_generate(buf);assert lib.ecc_verify(buf)
 return s
def bcd(n):return (n//10)*16+n%10
def addr(s,lba):
 n=lba+150;s[12:15]=bytes([bcd(n//4500),bcd(n//75%60),bcd(n%75)])
with a.open('rb') as f:
 def sec(n):f.seek(n*2352);return bytearray(f.read(2352))
 # Verify EDC/ECC against untouched trusted data before generating any output.
 for n in [16,24,335,920,927]:
  s=sec(n);assert edc(s[16:2072])==struct.unpack_from('<I',s,2072)[0];assert lib.ecc_verify((ctypes.c_ubyte*2352).from_buffer(s))
 edits={};table=bytearray().join(sec(n)[24:2072] for n in range(24,37))
 assert struct.unpack_from('<I',table,38*4)[0]==0x6d000398
 shifted=0
 for i in range(6200):
  v=struct.unpack_from('<I',table,i*4)[0];lba=v&0x7fffff
  if lba>=928:struct.pack_into('<I',table,i*4,(v&0xff800000)|(lba+8));shifted+=1
 struct.pack_into('<I',table,38*4,920) # Full16-sector owned overlay.
 for n in range(24,37):
  s=sec(n);s[24:2072]=table[(n-24)*2048:(n-23)*2048];edits[n]=fix(s)
 s=sec(16);count=a.stat().st_size//2352+8
 struct.pack_into('<I',s,24+80,count);struct.pack_into('>I',s,24+84,count);edits[16]=fix(s)
 overlay=bytearray(0x8000)
 for i in range(8):overlay[i*2048:(i+1)*2048]=sec(920+i)[24:2072]
 assert struct.unpack_from('<I',overlay,0x130)[0]==0x241101c0
 assert struct.unpack_from('<I',overlay,0x4fc)[0]==0x0c004969
 struct.pack_into('<I',overlay,0x130,0x241100e0)
 struct.pack_into('<I',overlay,0x4fc,0x0c075a00) # jal801d6800
 overlay[0x4000:0x4000+len(blob)]=blob
 # Outer cleanup call targets owned overlay wrapper, which then frees it.
 s=sec(347);assert struct.unpack_from('<I',s,24+508)[0]==0x0c00f541
 # Shared loader cleanup is patched transiently by naming hook only.
 with out.open('xb') as dest:
  for n in range(a.stat().st_size//2352):
   if n==928:
    for j in range(8,16):
     s=sec(920);s[24:2072]=overlay[j*2048:(j+1)*2048];addr(s,920+j);dest.write(fix(s))
   if 920<=n<928:
    s=sec(n);s[24:2072]=overlay[(n-920)*2048:(n-919)*2048];s=fix(s)
   else:s=edits.get(n) or sec(n)
   addr(s,n if n<928 else n+8);dest.write(s)
print(json.dumps({'source_sha256':SRC_SHA,'output_sha256':hashlib.file_digest(out.open('rb'),'sha256').hexdigest(),'inserted_sectors':8,'shifted_entries':shifted,'hook_bytes':len(blob),'status':'private research, not validated for distribution'},indent=2))
