#!/usr/bin/env python3
"""Private research builder: add module in unused trailer; never distribute disc.
Preserves all existing LBAs, ISO extents, file indices and overlay logical size.
ECC uses separately built libchdr/MAME cdrom.c (Aaron Giles, BSD-3-Clause).
No build is performed on import. Only input validation with --check-only.
"""
import argparse, ctypes, hashlib, json, struct, subprocess
from pathlib import Path
SECTOR=2352; PAYLOAD=2048; MASK=0x7fffff
EXT_OFFSET=0x22410; EXT_SIZE=5016; ROOT=6060

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('source',type=Path); p.add_argument('module',type=Path)
 p.add_argument('bootstrap',type=Path); p.add_argument('output',type=Path)
 p.add_argument('--ecc-library',default='/tmp/chrono_ecc.so')
 p.add_argument('--source-sha256',help='Optional caller-pinned source digest')
 p.add_argument('--title-stage',type=Path,help='Optional separately linked owned title stage ELF')
 p.add_argument('--check-only',action='store_true')
 a=p.parse_args()
 if a.output.exists() or a.output.resolve() in (a.source.resolve(),a.module.resolve(),a.bootstrap.resolve()):
  raise ValueError('Output must be a new file distinct from every input')
 source_hash=hashlib.file_digest(a.source.open('rb'),'sha256').hexdigest()
 if a.source_sha256 and source_hash!=a.source_sha256: raise ValueError('Source identity mismatch')
 module=a.module.read_bytes(); boot=a.bootstrap.read_bytes()
 if not module or len(boot)>EXT_SIZE or not boot: raise ValueError('Empty module/bootstrap or oversized bootstrap')
 padded=module+bytes((-len(module))%8); count=(len(padded)+2047)//2048
 lib=ctypes.CDLL(a.ecc_library)
 lib.ecc_generate.argtypes=[ctypes.c_void_p]; lib.ecc_verify.argtypes=[ctypes.c_void_p]
 lut=[]
 for n in range(256):
  for _ in range(8): n=(n>>1)^(0xd8018001 if n&1 else 0)
  lut.append(n)
 def edc(data):
  x=0
  for b in data: x=(x>>8)^lut[(x^b)&255]
  return x
 def verify(s):
  assert len(s)==2352 and s[15]==2 and not s[18]&0x20
  assert s[16:20]==s[20:24], 'XA subheader copies disagree'
  assert struct.unpack_from('<I',s,2072)[0]==edc(s[16:2072]), 'EDC mismatch'
  assert lib.ecc_verify((ctypes.c_ubyte*2352).from_buffer(s)), 'ECC mismatch'
 def repair(s):
  struct.pack_into('<I',s,2072,edc(s[16:2072]))
  lib.ecc_generate((ctypes.c_ubyte*2352).from_buffer(s)); verify(s); return s
 with a.source.open('rb') as src:
  size=a.source.stat().st_size; assert size%2352==0
  total=size//2352
  def sec(n):
   assert 0<=n<total
   src.seek(n*2352); return bytearray(src.read(2352))
  table=bytearray().join(sec(n)[24:2072] for n in range(24,37))
  old_table=bytes(table)
  words=struct.unpack_from('<6200I',table)
  assert all(x==0 for x in words[6060:]), 'Unused TOC slots are occupied'
  assert all(x&0x800000 for x in words[6055:6060]), 'Expected unused boundary aliases missing'
  start=words[6059]&MASK
  assert all((x&MASK)<=start for x in words[:6060]), 'Existing file extends beyond trailer'
  assert total-start==150, 'Unexpected trailer geometry; inspect source first'
  assert count<150 and start+count<=MASK
  overlay_start=words[40]&MASK; overlay_end=words[41]&MASK
  overlay_size=(overlay_end-overlay_start)*2048-(words[40]>>24)*8
  assert overlay_size==EXT_OFFSET+EXT_SIZE, f'Unexpected overlay logical size: {overlay_size:#x}'
  assert overlay_start==937 and overlay_end==1008, 'Unexpected inserted-sector layout'
  assert start==313062, 'Expected existing +10-sector layout'
  # Verify all trailer sectors really are unused, not merely an inferred range.
  for n in range(start,total):
   s=sec(n); verify(s); assert not any(s[24:2072]), 'Nonzero trailer content'
  edits={}
  def set_payload(n,data):
   assert len(data)==2048
   s=sec(n); verify(s); s[24:2072]=data; edits[n]=repair(s)
  overlay=bytearray().join(sec(n)[24:2072] for n in range(overlay_start,overlay_end))
  assert struct.unpack_from('<I',overlay,0x16c0)[0]==0x0c07d304, 'Party entry hook mismatch'
  for addr in (0x801e51f8,0x801e52a0):
   assert struct.unpack_from('<I',overlay,addr-0x801d2800)[0]==0x0c077dc4, 'Allocate direct prep signature mismatch'
  before=bytes(overlay[:EXT_OFFSET])
  overlay[EXT_OFFSET:EXT_OFFSET+EXT_SIZE]=boot+bytes(EXT_SIZE-len(boot))
  if a.title_stage:
   symbols={line.split()[2]:int(line.split()[0],16) for line in subprocess.check_output(['nm',str(a.title_stage)],text=True).splitlines() if len(line.split())==3}
   image=a.title_stage.read_bytes()
   shoff=struct.unpack_from('<I',image,32)[0];esz,num,idx=struct.unpack_from('<HHH',image,46)
   hs=[struct.unpack_from('<10I',image,shoff+i*esz) for i in range(num)]
   h=hs[idx];names=image[h[4]:h[4]+h[5]]
   for h in hs:
    name=names[h[0]:].split(b'\0')[0]
    if name not in [b'.font',b'.text',b'.rodata',b'.data',b'.bss']:continue
    addr,section_size=h[3],h[5]
    assert (0x801f4f10<=addr and addr+section_size<=0x801f5210) or (0x801f5340<=addr and addr+section_size<=0x801f5fa8)
    off=addr-0x801d2800
    assert not any(overlay[off:off+section_size]), 'Title section overlaps live bootstrap data'
    overlay[off:off+section_size]=bytes(section_size) if h[1]==8 else image[h[4]:h[4]+section_size]

   hooks={0x1dc4:(0x0c0750cc,'title_rebuild'),0x21f4:(0x0c0750cc,'title_rebuild'),0xf74:(0x0c0752f9,'continue_run'),0xf84:(0x0c075118,'title_run'),0x2344:(0x0c0049f8,'title_disp'),0x2354:(0x0c004985,'title_env'),0x2364:(0x0c004969,'title_draw'),0x264c:(0x0c0049f8,'title_disp'),0x2658:(0x0c004985,'title_env'),0x2664:(0x0c004969,'title_draw')}
   for off,(expected,name) in hooks.items():
    assert struct.unpack_from('<I',overlay,off)[0]==expected,(hex(off),'title hook mismatch')
    addr=symbols[name];assert 0x801f5340<=addr<0x801f5fa8
    struct.pack_into('<I',overlay,off,0x0c000000|((addr>>2)&0x3ffffff))
   for i in range(EXT_OFFSET):
    if not any(off<=i<off+4 for off in hooks):assert overlay[i]==before[i]
  else:assert bytes(overlay[:EXT_OFFSET])==before
  for offset in range((overlay_size+2047)//2048):
   original=sec(overlay_start+offset)[24:2072]
   updated=overlay[offset*2048:(offset+1)*2048]
   if original!=updated:set_payload(overlay_start+offset,updated)
  unused=count*2048-len(padded); assert unused%8==0 and 0<=unused//8<=255
  struct.pack_into('<I',table,ROOT*4,start|((unused//8)<<24))
  struct.pack_into('<I',table,(ROOT+1)*4,0x800000|(start+count))
  assert table[:ROOT*4]==old_table[:ROOT*4] and table[(ROOT+2)*4:]==old_table[(ROOT+2)*4:]
  for i in sorted({ROOT*4//2048,(ROOT+1)*4//2048}):
   set_payload(24+i,table[i*2048:(i+1)*2048])
  module_sectors=padded+bytes(count*2048-len(padded))
  for i in range(count): set_payload(start+i,module_sectors[i*2048:(i+1)*2048])
  actual=(struct.unpack_from('<I',table,(ROOT+1)*4)[0]&MASK)-(struct.unpack_from('<I',table,ROOT*4)[0]&MASK)
  assert actual*2048-(struct.unpack_from('<I',table,ROOT*4)[0]>>24)*8==len(padded)
  report={'source_sha256':source_hash,'module_sha256':hashlib.sha256(module).hexdigest(),
   'bootstrap_sha256':hashlib.sha256(boot).hexdigest(),'module_bytes':len(module),
   'module_logical_bytes':len(padded),'module_root_id':ROOT,'group9_local_id':6023,
   'module_lba':start,'module_sectors':count,'sentinel_lba':start+count,
   'overlay_logical_bytes':overlay_size,'bootstrap_bytes':len(boot),
   'overlay_extension_bytes':EXT_SIZE,'modified_sectors':sorted(edits),
   'moved_sectors':0,'edc_ecc_verified':True,'status':'private research, not release validated'}
  if a.title_stage:
   report['title_stage_sha256']=hashlib.sha256(image).hexdigest()
   report['title_stage_bytes']=len(image)
   report['title_hook_addresses']=[hex(0x801d2800+x) for x in hooks]
  if not a.check_only:
   with a.output.open('xb') as out:
    for n in range(total): out.write(edits[n] if n in edits else sec(n))
   assert a.output.stat().st_size==size
   report['output_sha256']=hashlib.file_digest(a.output.open('rb'),'sha256').hexdigest()
   a.output.with_suffix(a.output.suffix+'.metadata.json').write_text(json.dumps(report,indent=2)+'\n')
  else: report['status']='input validation only; no disc generated'
  print(json.dumps(report,indent=2))

if __name__=='__main__': main()
