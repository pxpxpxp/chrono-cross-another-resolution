"""Retained emulator diagnostic evidence; no claim of physical PVM validation."""
from pathlib import Path
import re,json
from PIL import Image
scenes=['cold','postshop_main','postshop_status','postshop_status_back','allocate_field','bone_items','bone_status','bone_items_again','bone_reentered_main','more_equip','more_elements','more_customize','more_saveload_menu']
out={}
for scene in scenes:
 p=Path(f'chrono_private/module192_{scene}.log');s=p.read_text();a=re.findall(r'CHRONO_GP1 mode=([0-9a-f]+) pc=([0-9a-f]+) ra=([0-9a-f]+)',s)
 restore=[];live=[]
 for mode,pc,ra in a:
  v=int(mode,16)
  # GPUfreeze(type0) replays saved control registers before CPU restore.
  if pc=='00000000' and ra=='f0001234':restore.append(mode)
  else:live.append(mode)
 assert live and not any(int(v,16)&0x24 for v in live),(scene,live)
 captures=[list(map(int,x)) for x in re.findall(r'capture \d+ (\d+)x(\d+)',s)]
 assert captures and all(h<=240 for w,h in captures),(scene,captures)
 item={'live_gp1_modes':sorted(set(live)),'live_writes':len(live),'interlace_bit5_clear':True,'high_vertical_bit2_clear':True,'capture_sizes':sorted(set(map(tuple,captures))),'initial_state_restore_writes':restore}
 png=Path(f'chrono_private/module192_{scene}.png')
 if png.exists():item['final_png_size']=Image.open(png).size
 out[scene]=item
r={'scope':'192 emulator HLE/interpreter: cold native-card load and retained-state menu/field transitions. Initial GPUfreeze register replay listed separately, not a game CPU write. Not physical hardware proof; not every menu/battle/Disc2 tested.','source_reference':'Emulator plugins/gpulib/gpu.c GPUfreeze type0 replays registers8..2; diagnostic prints PC/RA before CPU restore.','scenes':out}
Path('chrono_rebuild/font_audit/pvm192/video_evidence.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
