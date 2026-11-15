"""Bounded retained-chain audit; metadata only, no pixels or guest writes."""
from pathlib import Path
import struct,json,hashlib
ROOT=Path(__file__).resolve().parent
paths=[Path('chrono_private/module195_continue_open197.ram'),Path('chrono_private/module195_range202_continue_open197.ram')]
def graph(b,root):
 out=[];seen=set();o=root
 for _ in range(512):
  assert o%4==0 and 0<=o<=len(b)-4 and o not in seen
  seen.add(o);t=struct.unpack_from('<I',b,o)[0];n=t>>24
  assert o+4*(n+1)<=len(b)
  p=list(struct.unpack_from('<%dI'%n,b,o+4))
  out.append({'offset':o,'n':n,'words':p})
  if t&0x800000:return out
  o=t&0x1fffff
 raise AssertionError('no terminal')
results=[]
for path in paths:
 b=path.read_bytes()
 for bank in (0,0x3e80):
  g=graph(b,0x1cb65c+bank)
  assert len(g)==85
  text=g[:59];assert all(x['n']==9 and x['words'][0]>>24==0x2c and x['words'][2]>>16==0x2c3c for x in text)
  assert all(x['offset']==0x1cb65c+bank-40*i for i,x in enumerate(text))
  frame=g[59:71];assert len(frame)==12 and all(x['n']==9 for x in frame)
  assert [x['words'][0]>>24 for x in g[71:78]]==[0xe1,0x64,0xe1,0x64,0xe1,0x64,0x20]
  assert not any(any(w>>24 in (0xe3,0xe4,0xe5) for w in x['words'][:1]) for x in g)
  results.append({'file':str(path),'sha256':hashlib.sha256(b).hexdigest(),'bank':bank,'packets':len(g),'text':59,'frame_quads':12,'frame_sprites':3,'cursor':g[77],'periods':[x for x in text if x['words'][1]>>16==344],'geometry':g[59:78],'tail':g[78:]})
(ROOT/'graph_metadata.json').write_text(json.dumps(results,indent=2)+'\n')
print('PASS 4 retained graphs,59 text packets,12 frame FT4,3 sprites,1 triangle, bounded terminal; inherited clip unresolved')
