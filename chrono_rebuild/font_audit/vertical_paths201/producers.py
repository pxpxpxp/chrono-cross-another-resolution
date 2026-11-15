import json,struct
from pathlib import Path
s=Path('chrono_private/migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin');f=s.open('rb')
def sec(n):f.seek(n*2352);return f.read(2352)[24:2072]
w=struct.unpack_from('<6200I',b''.join(sec(n)for n in range(24,37)));roots=sorted({x['candidate_root']for x in json.load(open(Path(__file__).with_name('calls.json')))['calls']} -{6054});out=[]
for root in roots:
 a=w[root]&0x7fffff;z=w[root+1]&0x7fffff;b=b''.join(sec(n)for n in range(a,z));records=[]
 for i in range(0,len(b)-68,4):
  v=struct.unpack_from('<I',b,i)[0]
  if v>>26 not in(9,13)or (v>>21)&31 or v&65535 not in(448,480,512):continue
  reg=(v>>16)&31
  for k in range(4,68,4):
   q=struct.unpack_from('<I',b,i+k)[0]
   if q>>26==0x29 and(q>>16)&31==reg and q&65535 in(6,14,0x10,0x14):records.append({'constant_offset':i,'constant':v&65535,'store_offset':i+k,'field_offset':q&65535,'base_reg':(q>>21)&31})
 if records:out.append({'root':root,'candidates':records})
Path(__file__).with_name('producer_candidates.json').write_text(json.dumps(out,indent=2));print(out)
