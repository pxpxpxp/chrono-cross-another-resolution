from PIL import Image,ImageChops
from pathlib import Path
import json
scenes=['bone_items','bone_items_reentry','more_equip','more_elements','more_customize','more_saveload_menu'];out={}
for scene in scenes:
 a=Image.open(f'chrono_private/module183_{scene}.png');b=Image.open(f'chrono_private/module186_{scene}.png');box=ImageChops.difference(a,b).getbbox();assert box is None,(scene,box);out[scene]='wholeframe pixel-identical capacitybaseline183'
Path('chrono_rebuild/font_audit/integration186/unaffected_pixels.json').write_text(json.dumps(out,indent=2));print(len(out),'unaffected scenes exact')
