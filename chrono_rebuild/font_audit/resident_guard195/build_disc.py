"""Private controlled test. Pins source; replaces proven resident CRT extent only."""
from pathlib import Path
import struct,hashlib,json,ctypes
r=Path('chrono_rebuild/font_audit/resident_guard195');src=Path('chrono_private/chrono_module192.bin');out=Path('chrono_private/chrono_module195.bin')
assert not out.exists();assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()=='6057cf05f34a1990a2b22d828a2500aa76972b009cb39a6c6c83a04feb102841'
exe=Path('chrono_private/resident195/SLUS_010.41').read_bytes();assert hashlib.sha256(exe).hexdigest()=='9a5453bf09d7f5c71a6451d255471374fb2d7cc5f3dfb1ea51223a5c88cdda47'
e=(r/'study.elf').read_bytes();shoff=struct.unpack_from('<I',e,32)[0];sz,n,si=struct.unpack_from('<HHH',e,46);secs=[struct.unpack_from('<10I',e,shoff+i*sz)for i in range(n)];ss=secs[si];names=e[ss[4]:ss[4]+ss[5]]
s=next(s for s in secs if names[s[0]:].split(b'\0')[0]==b'.text');code=e[s[4]:s[4]+s[5]];assert len(code)==172 and s[3]==0x80010008
assert struct.unpack_from('<II',exe,2048+0x3c34)==(0x3c028006,0x8c423ee8)
new=bytearray(exe);new[2056:2056+172]=code;struct.pack_into('<II',new,2048+0x3c34,0x08004021,0)
lib=ctypes.CDLL('/tmp/chrono_ecc.so');lib.ecc_generate.argtypes=[ctypes.c_void_p];lib.ecc_verify.argtypes=[ctypes.c_void_p]
lut=[]
for i in range(256):
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 lut.append(x)
def edc(b):
 x=0
 for v in b:x=(x>>8)^lut[(x^v)&255]
 return x
edits={}
with src.open('rb')as f:
 for i in range(len(exe)//2048):
  p=new[i*2048:(i+1)*2048]
  if p==exe[i*2048:(i+1)*2048]:continue
  lba=38+i;f.seek(lba*2352);b=bytearray(f.read(2352));assert b[24:2072]==exe[i*2048:(i+1)*2048];assert lib.ecc_verify((ctypes.c_ubyte*2352).from_buffer(b));b[24:2072]=p;struct.pack_into('<I',b,2072,edc(b[16:2072]));lib.ecc_generate((ctypes.c_ubyte*2352).from_buffer(b));assert lib.ecc_verify((ctypes.c_ubyte*2352).from_buffer(b));edits[lba]=b
 f.seek(0)
 with out.open('xb')as g:
  for i in range(src.stat().st_size//2352):b=f.read(2352);g.write(edits.get(i,b))
report={'status':'Controlled private cold-test only, no release','source_sha256':hashlib.file_digest(src.open('rb'),'sha256').hexdigest(),'output_sha256':hashlib.file_digest(out.open('rb'),'sha256').hexdigest(),'startup_sha256':hashlib.sha256(code).hexdigest(),'changed_sectors':sorted(edits),'writer_jump':'80013c34 ->80010084','edc_ecc_verified':True}
(r/'disc_report.json').write_text(json.dumps(report,indent=2));Path('chrono_rebuild/font_audit/module195_manifest.json').write_text(json.dumps(report,indent=2));out.with_suffix('.cue').write_text('FILE "chrono_module195.bin" BINARY\n TRACK 01 MODE2/2352\n  INDEX 01 00:00:00\n');print(report)
