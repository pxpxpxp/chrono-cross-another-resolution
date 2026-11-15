from pathlib import Path
import struct,hashlib,json,bisect
src=Path('chrono_private/migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin'); expected='01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da'
with src.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
exe=Path('/tmp/chrono_extracted/SLUS_010.41').read_bytes();payload=exe[2048:]
with src.open('rb')as f:
 def sec(i):f.seek(i*2352);b=f.read(2352);return b
 table=b''.join(sec(i)[24:2072]for i in range(24,37));words=struct.unpack_from('<6200I',table)
 entries=[]
 last=max(i for i,w in enumerate(words)if w);sentinel=last;end=words[last]&0x7fffff
 for i,w in enumerate(words[:last]):
  entries.append({'root':i,'lba':w&0x7fffff,'pad':w>>24<<3,'empty_marker':bool(w&0x800000)})
 patterns={'PSX_EXE_header':b'PS-X EXE','original_writer36':payload[0x3c34:0x3c58],'original_startup172':payload[8:180],'literal_GP1':struct.pack('<I',0x1f801814),'writer_address':struct.pack('<I',0x80013c34),'dispatch_slot_address':struct.pack('<I',0x80063da8)}
 ram=Path('chrono_private/module195_attract.ram')
 if ram.exists():patterns['attract_caller_da390_32bytes']=ram.read_bytes()[0xda380:0xda3a0]
 hits={k:[]for k in patterns}; mmio=[];counts={'form1':0,'form2':0,'other':0};limits=[]
 # Whole raw disc stream, use contiguous form1 payload chunks; don't join across form2.
 carry=b'';carry_lba=0
 for first in range(0,src.stat().st_size//2352,128):
  f.seek(first*2352);raw=f.read(128*2352);d=bytearray();mapl=[]
  for j in range(len(raw)//2352):
   s=raw[j*2352:(j+1)*2352];kind='form1'if s[15]==2 and not(s[18]&32)else'form2'if s[15]==2 else'other';counts[kind]+=1
   # fixed logical slots avoid falsely joining payloads across excluded sectors
   d.extend(s[24:2072]if kind=='form1'else bytes(2048));mapl.append(kind)
  data=carry+bytes(d);base=(first-1)*2048 if carry else first*2048
  for name,pat in patterns.items():
   p=0
   while True:
    p=data.find(pat,p)
    if p<0:break
    glob=base+p;lba,off=divmod(glob,2048)
    if p+len(pat)>len(carry) and (name=='PSX_EXE_header'or glob%4==0):hits[name].append({'lba':lba,'payload_offset':off})
    p+=1
  p=0
  while True:
   p=data.find(b'\x80\x1f',p)
   if p<0:break
   if (base+p)%4==0 and p+68<=len(data):
    w=struct.unpack_from('<I',data,p)[0]
    if w>>26==15:
     reg=(w>>16)&31
     for k in range(4,68,4):
      q=struct.unpack_from('<I',data,p+k)[0]
      if q>>26 in(0x23,0x2b)and ((q>>21)&31)==reg and q&65535==0x1814 and p+k>=len(carry):mmio.append({'lba':(base+p)//2048,'offset':(base+p)%2048,'distance':k,'kind':'write'if q>>26==0x2b else'read','base_register':reg})
   p+=2
  carry=bytes(d[-2048:])
 starts=[e['lba']for e in entries];monotonic=starts==sorted(starts)
 def annotate(h):
  if monotonic:
   i=bisect.bisect_right(starts,h['lba'])-1
   if 0<=i<len(entries):h['candidate_root']=i;h['root_sector_offset']=h['lba']-starts[i]
 for h in sum(hits.values(),[])+mmio:annotate(h)
 result={'source_sha256':expected,'table_entries':len(entries),'empty_marked_entries':sum(e['empty_marker']for e in entries),'sentinel_lba':end,'table_lbas_monotonic':monotonic,'sector_types':counts,'patterns':hits,'lui_direct_mmio_candidates':mmio,'limits':['Form1 payload scan only; Form2 excluded, compressed or encoded code unclassified.','Aligned literal/signature matches are not executable classification.','LUI/direct-MMIO candidates may clobber base register in intervening instructions.','Root attribution is interval-based, not proof of native loader execution.']}
 Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2));print({k:len(v)for k,v in hits.items()},'MMIO',len(mmio),'entries',len(entries),counts)
