from pathlib import Path
import json,struct,importlib.util
from PIL import Image,ImageChops
spec=importlib.util.spec_from_file_location('trace','chrono_rebuild/font_audit/video_range202/parse_trace.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
base=Path('chrono_private/module195_continue_open197.ram').read_bytes();rows=[]
for name in ['open','load','newgame']:
 p=Path('chrono_private/disc2_module_'+name+'204');ram=p.with_suffix('.ram').read_bytes();assert ram[0x10008:0x100b4]==base[0x10008:0x100b4];assert struct.unpack_from('<II',ram,0x13c34)==(0x08004021,0)
 r=m.parse(p.with_suffix('.log').read_text());assert not r['anomalies'];assert all(x['classification']in ('guarded_game_writer','verified_initial_core_sequence')for x in r['modes'])
 a=Image.open(p.with_suffix('.png'));r['scene']=name;r['image_size']=a.size;r['guard_identity_intact']=True
 if name=='open':
  b=Image.open('chrono_private/module195_continue_open197.png');r['pixel_identical_to_disc1_candidate195']=a.size==b.size and ImageChops.difference(a,b).getbbox() is None
 rows.append(r)
Path(__file__).with_name('runtime_results.json').write_text(json.dumps(rows,indent=2));print([(r['scene'],r['image_size'],len(r['modes']),len(r['anomalies']))for r in rows])
