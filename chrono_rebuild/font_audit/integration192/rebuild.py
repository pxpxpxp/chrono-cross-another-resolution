"""Private136 research disc. No publication. EDC/ECC libchdr/MAME Aaron Giles BSD3."""
from pathlib import Path
import sys,struct,hashlib,json,ctypes
sys.path.insert(0,'chrono_rebuild/tools');from plan_items_helper192 import inspect
src=Path('chrono_private/chrono_module128.bin');out=Path('chrono_private/chrono_module192.bin');assert not out.exists()
sha='628c4709429b8128006e088b6c9ae889ca050dc9b34c544f9329334c8af45e42';helper=Path('chrono_private/helper192/helper.bin').read_bytes();plan=inspect(src,sha,helper)
r=Path('chrono_rebuild/font_audit/integration192');m=json.loads((r/'build_report.json').read_text());main=Path('chrono_private/integration192/main.bin').read_bytes();boot=Path('chrono_private/integration192/boot.bin').read_bytes();assert hashlib.sha256(main).hexdigest()==m['main_sha256']and hashlib.sha256(boot).hexdigest()==m['boot_sha256']
S=2352;P=2048;lib=ctypes.CDLL('/tmp/chrono_ecc.so');lib.ecc_generate.argtypes=[ctypes.c_void_p];lib.ecc_verify.argtypes=[ctypes.c_void_p];lut=[]
for i in range(256):
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 lut.append(x)
def edc(d):
 x=0
 for b in d:x=(x>>8)^lut[(x^b)&255]
 return x
with src.open('rb')as f:
 def sec(n):f.seek(n*S);return bytearray(f.read(S))
 edits={}
 def payload(n,p):
  assert len(p)==P;s=sec(n);assert edc(s[16:2072])==struct.unpack_from('<I',s,2072)[0]and lib.ecc_verify((ctypes.c_ubyte*S).from_buffer(s));s[24:2072]=p;struct.pack_into('<I',s,2072,edc(s[16:2072]));lib.ecc_generate((ctypes.c_ubyte*S).from_buffer(s));assert lib.ecc_verify((ctypes.c_ubyte*S).from_buffer(s));edits[n]=s
 table=bytearray().join(sec(n)[24:2072]for n in range(24,37));old=bytes(table);w=struct.unpack_from('<6200I',table)
 assert w[40]&0x7fffff==937 and w[41]&0x7fffff==1008
 ov=bytearray().join(sec(n)[24:2072]for n in range(937,1008));oldov=bytes(ov)
 # Only existing bootstrap and cleanup/fallback/state regions; preserve title stage.
 for a,b in [(0,0x300),(0x600,0x710)]:ov[0x22410+a:0x22410+b]=boot[a:b]
 assert ov[0x22710:0x22a10]==oldov[0x22710:0x22a10]
 for i in range(71):
  if ov[i*P:(i+1)*P]!=oldov[i*P:(i+1)*P]:payload(937+i,ov[i*P:(i+1)*P])
 for i in range(8):payload(313062+i,(main+bytes(256))[i*P:(i+1)*P])
 p=plan['storage'];struct.pack_into('<I',table,6062*4,p['table_word']);struct.pack_into('<I',table,6063*4,p['new_sentinel'])
 for i in range(13):
  if table[i*P:(i+1)*P]!=old[i*P:(i+1)*P]:payload(24+i,table[i*P:(i+1)*P])
 hp=helper.ljust(p['sectors']*P,b'\0')
 for i in range(p['sectors']):payload(p['lba']+i,hp[i*P:(i+1)*P])
 with out.open('xb')as g:
  for n in range(src.stat().st_size//S):g.write(edits[n]if n in edits else sec(n))
report={'source_sha256':sha,'output_sha256':hashlib.file_digest(out.open('rb'),'sha256').hexdigest(),'changed_sectors':sorted(edits),'moved_sectors':0,'edc_ecc_verified':True,'status':'private runtime candidate, not validated/release'}
out.with_suffix('.metadata.json').write_text(json.dumps(report,indent=2));(r/'disc_report.json').write_text(json.dumps(report,indent=2));Path('chrono_rebuild/font_audit/module192_manifest.json').write_text(json.dumps(report,indent=2));out.with_suffix('.cue').write_text('FILE "chrono_module192.bin" BINARY\n TRACK 01 MODE2/2352\n  INDEX 01 00:00:00\n');print(report)
