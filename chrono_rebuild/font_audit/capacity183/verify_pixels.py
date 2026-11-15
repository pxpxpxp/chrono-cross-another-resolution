from PIL import Image,ImageChops
from pathlib import Path
import json
out={}
for scene in ['postshop_status','bone_items','bone_status','bone_items_reentry','more_equip','more_elements','more_customize','more_saveload_menu','controller_field','controller_battle','controller_quit','allocate_actual','allocate_cancelled']:
 a=Image.open(f'chrono_private/module182_{scene}.png');b=Image.open(f'chrono_private/module183_{scene}.png');assert a.size==b.size
 bbox=ImageChops.difference(a,b).getbbox();assert bbox is None,(scene,bbox);out[scene]='whole frame pixel-identical182'
Path('chrono_rebuild/font_audit/capacity183/runtime_pixels.json').write_text(json.dumps(out,indent=2));print(len(out),'capacity-only exact whole frames pass')
