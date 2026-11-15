import struct,json,hashlib
from pathlib import Path
paths=['module195_cold','module195_continue_open197','module195_continue_cancel_newgame197','original_cold_cancel_exact','original_cold_native_loaded']
out=[]
for name in paths:
 p=Path('chrono_private')/(name+'.ram');b=p.read_bytes();u=lambda a:struct.unpack_from('<I',b,a&0x1fffff)[0]
 h=u(0x8007ee48);seen=set();rows=[]
 for _ in range(8192):
  assert 0x80000000<=h<=0x801ffff8 and h%4==0 and h not in seen
  seen.add(h);end,w=u(h),u(h+4);prev=0x80000000|((w&0x1fffff)<<2);status=(w>>21)&7
  if h>=0x801c0000:rows.append({'header':hex(h),'end':hex(end),'status':status,'previous':hex(prev),'bytes':end-h-8 if end else None})
  if prev>=h:break
  h=prev
 out.append({'file':str(p),'sha256':hashlib.sha256(b).hexdigest(),'overlay_global':hex(u(0x800e1504)),'high_live_heap':rows})
Path(__file__).with_name('heap_extent.json').write_text(json.dumps(out,indent=2)+'\n')
for x in out:
 print(x['file']);print('\n'.join(str(r) for r in x['high_live_heap'] if int(r['header'],16)>=0x801d0000))
