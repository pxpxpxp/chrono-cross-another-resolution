from pathlib import Path
import struct,hashlib,json,re
from PIL import Image,ImageChops
r=Path('chrono_rebuild/font_audit/resident_guard195');elf=(r/'study.elf').read_bytes();off=struct.unpack_from('<I',elf,32)[0];sz,n,si=struct.unpack_from('<HHH',elf,46);secs=[struct.unpack_from('<10I',elf,off+i*sz)for i in range(n)];s=next(s for s in secs if s[3]==0x80010008 and s[5]==172);code=elf[s[4]:s[4]+172];rows=[]
for p in sorted(Path('chrono_private').glob('module195*.ram')):
 b=p.read_bytes();assert b[0x10008:0x100b4]==code,p;assert struct.unpack_from('<II',b,0x13c34)==(0x08004021,0),p
 log=p.with_suffix('.log');v=re.findall(r'CHRONO_GP1 mode=(\w+) pc=(\w+) ra=(\w+)',log.read_text());live=[x for x in v if x[1]!='00000000'];assert live and all(not int(x[0],16)&0x24 for x in live),p
 row={'scene':p.stem,'writes':len(live),'startup_and_hook_intact':True,'all_nonboot_modes_progressive':True,'guard_pc_writes':sum(x[1]=='800100a8'for x in live),'other_context_pcs':sorted(set(x[1]for x in live if x[1]!='800100a8'))}
 original=Path(str(p.with_suffix('.png')).replace('module195','module192'));current=p.with_suffix('.png')
 if original.exists() and current.exists():
  a=Image.open(original).convert('RGB');b=Image.open(current).convert('RGB');row['same_dimensions']=a.size==b.size
  if a.size==b.size:row['pixel_identical_to192']=ImageChops.difference(a,b).getbbox()is None
 rows.append(row)
result={'scope':'Retained emulator scenes listed individually: cold native-card load, merchant/menu, fresh NewGame/dream and first natural battle through return. No Disc2/allmovies/hardware proof. Geometry unchanged from192.','scenes':rows,'writes':sum(x['writes']for x in rows)};(r/'runtime_evidence.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
