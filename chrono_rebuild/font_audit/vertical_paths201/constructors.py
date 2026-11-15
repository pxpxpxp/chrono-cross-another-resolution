import struct,json,bisect
from pathlib import Path
s=Path('chrono_private/migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin');f=s.open('rb')
def sec(n):f.seek(n*2352);return f.read(2352)[24:2072]
t=b''.join(sec(n)for n in range(24,37));w=struct.unpack_from('<6200I',t);last=max(i for i,v in enumerate(w)if v);starts=[v&0x7fffff for v in w[:last]]
pat=struct.pack('<I',0x0c004489);hits=[];carry=b''
for first in range(0,s.stat().st_size//2352,128):
 f.seek(first*2352);raw=f.read(128*2352);d=b''.join(raw[j+24:j+2072]if raw[j+15]==2 and not raw[j+18]&32 else bytes(2048)for j in range(0,len(raw),2352));b=carry+d;base=(first-1)*2048 if carry else first*2048;p=0
 while True:
  p=b.find(pat,p)
  if p<0:break
  if (base+p)%4==0 and p>=len(carry):
   q=base+p;lba,off=divmod(q,2048);root=bisect.bisect_right(starts,lba)-1;const=[]
   for k in range(max(0,p-128),min(len(b)-3,p+12),4):
    z=struct.unpack_from('<I',b,k)[0]
    if z>>26 in(9,13) and ((z>>21)&31)==0 and z&65535 in(224,240,256,288,448,480,512,640,1):const.append({'relative_bytes':k-p,'register':(z>>16)&31,'constant':z&65535})
   hits.append({'lba':lba,'offset':off,'candidate_root':root,'root_byte_offset':(lba-starts[root])*2048+off,'nearby_constants':const})
  p+=1
 carry=d[-2048:]
Path(__file__).with_name('constructors.json').write_text(json.dumps({'target':'80011224 SetDefDispEnv','calls':hits,'limitations':'Raw aligned JAL matches, not all indirect calls; preceding constants are candidates not proven DISPENV assignments.'},indent=2));print(len(hits));print([(h['candidate_root'],h['root_byte_offset'],h['nearby_constants'])for h in hits])
