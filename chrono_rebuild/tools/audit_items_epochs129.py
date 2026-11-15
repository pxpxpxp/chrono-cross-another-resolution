"""Read-only OT epoch audit; emits metadata, never copies guest bytes."""
import struct,json,hashlib
from pathlib import Path
r=Path('chrono_rebuild/font_audit/aspect129'); reports=[]
for name in ['original128_bone_items','module128_bone_items','module128_bone_items_reentry']:
 b=Path('chrono_private/'+name+'.ram').read_bytes()
 def u(a):return struct.unpack_from('<I',b,a&0x1fffff)[0]
 h=u(0x801f405c)+0x86c; seen=set(); packets=[]; desc=[]; env={}; epoch=0
 for index in range(4096):
  assert 0x80000000<=h<=0x801ffffc and h%4==0 and h not in seen
  seen.add(h);t=u(h);n=t>>24;p=[u(h+4+4*j)for j in range(n)];op=p[0]>>24 if p else 0
  if 0xe1<=op<=0xe6:
   value=p[0]&0xffffff
   if env.get(op)!=value:epoch+=1
   env[op]=value
  hit=False
  if n>=4 and op in (0x64,0x66,0x2c,0x2e) and p[2]>>16==0x2c20:
   x=struct.unpack('<h',struct.pack('<H',p[1]&65535))[0];y=p[1]>>16
   if x>=246 and 334<=y<=394:
    hit=True;desc.append({'index':index,'x':x,'y':y,'epoch':epoch,'draw_env':dict(env)})
  packets.append({'op':op,'description':hit})
  if t&0x800000:break
  h=0x80000000|(t&0xffffff)
 else:raise AssertionError('unterminated')
 assert desc
 a,z=desc[0]['index'],desc[-1]['index']
 other=[{'index':i,'op':packets[i]['op']}for i in range(a,z+1)if packets[i]['op'] and not packets[i]['description']]
 reports.append({'snapshot':name,'sha256':hashlib.sha256(b).hexdigest(),'description_packets':len(desc),'epochs':sorted(set(x['epoch']for x in desc)),'first':a,'last':z,'interleaved_non_description':other,'glyph_metadata':desc})
(r/'description_epochs.json').write_text(json.dumps(reports,indent=2))
for x in reports:print(x['snapshot'],x['description_packets'],x['epochs'],x['interleaved_non_description'])
