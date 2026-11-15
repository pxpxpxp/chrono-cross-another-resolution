from pathlib import Path
import struct,json,hashlib
exe=Path('/tmp/chrono_extracted/SLUS_010.41').read_bytes();b=exe[2048:];references=[]
for off in range(0,len(b)-3,4):
 w=struct.unpack_from('<I',b,off)[0];target=None;kind=''
 if w>>26 in(2,3):target=0x80000000|((w&0x3ffffff)<<2);kind='directJ/JAL'
 elif 0x80010008<=w<0x800100b4:target=w;kind='absoluteWord'
 if target is not None and 0x80010008<=target<0x800100b4:references.append({'at':hex(0x80010000+off),'target':hex(target),'kind':kind})
# Exclude the startup's own local BNE; this is an aligned word/pointer scan, not a complete computed-call proof.
obs=[]
for p in sorted(Path('chrono_private').glob('module192*.ram')):
 with p.open('rb') as f:f.seek(0x10000);a=f.read(0xb4)
 obs.append({'name':p.name,'startup_prefix_original':a==b[:0xb4]})
assert obs and all(x['startup_prefix_original']for x in obs)
result={'source_exe_sha':hashlib.sha256(exe).hexdigest(),'psx_entry':hex(struct.unpack_from('<I',exe,16)[0]),'loaded_range':['80010000','800a3800'],'crt_clear_range':['8006ce28','8008e488'],'bios_heap_argument_start':'8008e48c','native_heap_init_start':'80120000','native_heap_init_size':'000df000','native_heap_call':'8001a430 ->8003d92c','aligned_direct_interior_refs':references,'retained192_observations':obs,'limitations':'Retained scenes and bounded executable aligned-pointer/JAL scan are not proof of all future computed writes/entrypoints/Disc2. Native startup block is existing resident executable code, not zero padding.'}
Path('chrono_rebuild/font_audit/resident_guard195/lifetime_results.json').write_text(json.dumps(result,indent=2));print('observations',len(obs),'refs',references)
