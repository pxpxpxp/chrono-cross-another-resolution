from pathlib import Path
import hashlib,struct,json,ctypes
src=Path('chrono_private/disc2_input/extracted/Chrono Cross (Disc 2).bin');out=Path('chrono_private/disc2_module204.bin');ref=Path('chrono_private/chrono_module195.bin');expected='e6d84ccc62d505fea598d4fcdbc491eb69298215c4545fae2e6a2d686512a4aa'
assert hashlib.file_digest(out.open('rb'),'sha256').hexdigest()==expected
fs=[p.open('rb')for p in(src,out,ref)]
def sec(k,n):fs[k].seek(n*2352);return fs[k].read(2352)
def payload(k,n):return sec(k,n)[24:2072]
def table(k):return struct.unpack_from('<6200I',b''.join(payload(k,n)for n in range(24,37)))
w=[table(k)for k in range(3)]
def filehash(k,i):
 a=w[k][i]&0x7fffff;z=w[k][i+1]&0x7fffff;n=(z-a)*2048-(w[k][i]>>24)*8
 if w[k][i]&0x800000:return None
 assert n>=0
 h=hashlib.sha256();remain=n
 fs[k].seek(a*2352)
 for first in range(a,z,128):
  b=fs[k].read(min(128,z-first)*2352)
  for j in range(0,len(b),2352):q=min(2048,remain);h.update(b[j+24:j+24+q]);remain-=q
 assert remain==0;return n,h.hexdigest()
changes={0,38,40,226};native=0
for i in range(6059):
 want=filehash(2,i)if i in changes else filehash(0,i);assert filehash(1,i)==want,('root',i);native+=1
owned={}
for i in(6060,6061,6062):assert filehash(1,i)==filehash(2,i);owned[i]=filehash(1,i)
assert payload(0,23)==payload(1,23) and payload(0,37)==payload(1,37)
# ISO directory/name records and path tables unchanged. PVD differs only volume size.
for n in(17,18,19,20,21,22):assert payload(0,n)==payload(1,n)
a=bytearray(payload(0,16));b=payload(1,16);struct.pack_into('<I',a,80,315400);struct.pack_into('>I',a,84,315400);assert a==b
assert all((w[1][i]&0x7fffff)==315250 and w[1][i]&0x800000 for i in range(6054,6060));assert w[1][6063]==0x800000|315285;assert not any(w[1][6064:])
# Physical MSF every sector; ECC every changed/replacement/appended Form1 sector.
lib=ctypes.CDLL('/tmp/chrono_ecc.so');lib.ecc_verify.argtypes=[ctypes.c_void_p]
lut=[]
for i in range(256):
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 lut.append(x)
verified=0;different=0;delta=0
# Check all output sectors' address and ECC for changed data relative to shifted native counterpart.
fs[1].seek(0)
for n in range(315400):
 s=bytearray(fs[1].read(2352));x=n+150;vals=(x//4500,x//75%60,x%75);assert s[12:15]==bytes(v//10*16+v%10 for v in vals)
 if n<928:old=n
 elif n<936:old=None
 elif n<1006:old=n-8
 elif n<1008:old=None
 else:old=n-10
 orig=sec(0,old)if old is not None else None
 if orig is None or s[16:]!=orig[16:]:
  different+=1
  if s[15]==2 and not s[18]&32:
   edc=0
   for byte in s[16:2072]:edc=(edc>>8)^lut[(edc^byte)&255]
   assert edc==struct.unpack_from('<I',s,2072)[0],('EDC',n)
   assert lib.ecc_verify((ctypes.c_ubyte*2352).from_buffer(s)),n
   verified+=1
for n in range(315285,315400):assert not any(payload(1,n))
r={'output_sha256':expected,'native_roots_checked':native,'changed_roots_match195':sorted(changes),'owned_modules':owned,'disc2_header_group_iso_metadata_preserved':True,'all_sector_msf_addresses_verified':315400,'different_sectors_edc_ecc_verified':verified,'remaining_blank_trailer_sectors':115,'status':'readback passed, no runtime or release assertion'}
Path(__file__).with_name('independent_readback.json').write_text(json.dumps(r,indent=2));print(r)
