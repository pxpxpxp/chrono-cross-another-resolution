from pathlib import Path
from PIL import Image
import numpy as np,struct,subprocess,json,shutil
out={};d=Path('chrono_rebuild/font_audit/checkpoint73');d.mkdir(exist_ok=True)
for n in ['main','controller_field','controller_battle','main_reopen','smoke_equip','smoke_status','smoke_elements']:
 f=Path('chrono_private')/f'module123_{n}.ram';subprocess.run(['python','chrono_rebuild/tools/verify_loaded_module.py','chrono_private/party123.elf',str(f)],stdout=subprocess.DEVNULL,check=True)
 b=f.read_bytes();s=struct.unpack_from('<I',b,0x18e018)[0]&0x1fffff;v=struct.unpack_from('<III',b,0x18e100);c=struct.unpack_from('<IIII',b,s+0x13000)
 a=np.array(Image.open(f.with_suffix('.png')));o=np.array(Image.open(f'chrono_private/module122_{n}.png'));diff=np.any(a!=o,axis=-1)
 outside=diff.copy();outside[33:37,336:341]=False;outside[33:37,48:53]=False;outside[61:66,16:39]=False
 out[n]={'identity':'PASS','output_bytes':v[1],'parser':c,'changed_pixels':int(diff.sum()),'outside_known_controller_cursor_regions':int(outside.sum()) if n.startswith('controller') else None}
 assert v[1]<77824 and c[2]==0
 if n.startswith('controller'):assert not outside.any()
 shutil.copy(f.with_suffix('.png'),d/f'actual123_{n}.png')
print(json.dumps(out,indent=2));(d/'runtime123.json').write_text(json.dumps(out,indent=2))
