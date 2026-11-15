"""Read-only runtime identity/ownership and retained-frame repeat check. No game data export."""
from pathlib import Path
import json,struct,subprocess,sys
from PIL import Image,ImageChops
v=sys.argv[1];capacity=int(sys.argv[2],0)if len(sys.argv)>2 else 0x3000;assert capacity in(0x3000,0x4000,0x5000,0x6000,0x7000,0x8000,0xa000);end=0x8018e208+capacity;p=Path('chrono_rebuild/font_audit/integration'+v);d={};n=len(Path('chrono_private/helper'+v+'/helper.bin').read_bytes())
for scene in ['postshop_status','bone_items','bone_status','bone_items_reentry','more_equip','more_elements','more_customize','more_saveload_menu']:
 ram='chrono_private/module'+v+'_'+scene+'.ram';r=Path(ram).read_bytes();assert len(r)==0x200000
 assert struct.unpack_from('<I',r,0x18e200)[0]==end;assert n<=capacity;assert not any(r[0x18e208+n:end&0x1fffff]);d[scene]={'owned_end':hex(end),'capacity':capacity,'unused_tail_zero':True}
 for key,elf in [('main','integration'+v+'/main.elf'),('helper','helper'+v+'/helper.elf')]:d[scene][key]=json.loads(subprocess.check_output(['python','chrono_rebuild/tools/verify_loaded_module.py','chrono_private/'+elf,ram]))
for scene in ['bone_items_again','bone_items_reentry']:
 a=Image.open('chrono_private/module'+v+'_bone_items.png').crop((238,148,497,218));b=Image.open('chrono_private/module'+v+'_'+scene+'.png').crop((238,148,497,218));assert ImageChops.difference(a,b).getbbox()is None
r=Path('chrono_private/module'+v+'_bone_exit_field.ram').read_bytes();d['field_helper_status']=(struct.unpack_from('<I',r,0x18e204)[0]>>21)&7;assert d['field_helper_status']==0;d['field_release']=True;d['bone_repeat_pixels_identical']=True
(p/('runtime'+v+'_lifecycle_verified.json')).write_text(json.dumps(d,indent=2));print(v,'eight scenes identities/ownership/tail, field release and Bone repeat ROI pass; not full visual or hardware validation')
