#!/usr/bin/env python3
"""Private research disc rebuild, not a release patch. Never overwrites source.
ECC provided by libchdr/MAME cdrom.c (Aaron Giles, BSD-3-Clause), built separately.
"""
import ctypes,hashlib,struct,sys,json
from pathlib import Path
SRC_SHA='868ebc1695368b76ee83da1c197bb00cd100bf098194d2fbe61468d43813ca05'
a,hook,out=map(Path,sys.argv[1:]);assert not out.exists() and a.resolve()!=out.resolve()
assert hashlib.file_digest(a.open('rb'),'sha256').hexdigest()==SRC_SHA
blob=hook.read_bytes();assert len(blob)<5024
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
 for n in [16,24,335,937,1005]:
  s=sec(n);assert edc(s[16:2072])==struct.unpack_from('<I',s,2072)[0];assert lib.ecc_verify((ctypes.c_ubyte*2352).from_buffer(s))
 edits={};table=bytearray().join(sec(n)[24:2072] for n in range(24,37))
 assert struct.unpack_from('<I',table,40*4)[0]&0x7fffff==937
 shifted=0
 for i in range(6200):
  v=struct.unpack_from('<I',table,i*4)[0];lba=v&0x7fffff
  if lba>=1006:struct.pack_into('<I',table,i*4,(v&0xff800000)|(lba+2));shifted+=1
 struct.pack_into('<I',table,40*4,(((71*2048-(0x22410+len(blob))+7)//8)<<24)|937) # Full16-sector owned overlay.
 for n in range(24,37):
  s=sec(n);s[24:2072]=table[(n-24)*2048:(n-23)*2048];edits[n]=fix(s)
 s=sec(16);count=a.stat().st_size//2352+2
 struct.pack_into('<I',s,24+80,count);struct.pack_into('>I',s,24+84,count);edits[16]=fix(s)
 overlay=bytearray(71*2048)
 for i in range(69):overlay[i*2048:(i+1)*2048]=sec(937+i)[24:2072]
 assert struct.unpack_from('<I',overlay,0x6ca0)[0]==0x241101c0
 assert struct.unpack_from('<I',overlay,0x16c0)[0]==0x0c004969
 struct.pack_into('<I',overlay,0x6ca0,0x241100e0)
 struct.pack_into('<I',overlay,0x16c0,0x0c07d304) # jal801f4c10
 overlay[0x22410:0x22410+len(blob)]=blob
 with out.open('xb') as dest:
  for n in range(a.stat().st_size//2352):
   if n==1006:
    for j in range(69,71):
     s=sec(937);s[24:2072]=overlay[j*2048:(j+1)*2048];addr(s,937+j);dest.write(fix(s))
   if 937<=n<1006:
    s=sec(n);s[24:2072]=overlay[(n-937)*2048:(n-936)*2048];s=fix(s)
   else:s=edits.get(n) or sec(n)
   addr(s,n if n<1006 else n+2);dest.write(s)
print(json.dumps({'source_sha256':SRC_SHA,'output_sha256':hashlib.file_digest(out.open('rb'),'sha256').hexdigest(),'inserted_sectors':2,'shifted_entries':shifted,'hook_bytes':len(blob),'status':'private research, not validated for distribution'},indent=2))
