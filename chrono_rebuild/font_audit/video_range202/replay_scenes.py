from pathlib import Path
import os,subprocess,shutil
from PIL import Image
root=Path.cwd();e=dict(os.environ)
for k in ['CC_TRANSFORM','CC_GAMEHOOK','CC_RAM_FIXTURE','CC_SAVE_STATE','CC_TEST_CARD_OUT']:e.pop(k,None)
e.update(CC_VIDEO_RANGE_TRACE='1',CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for source,frames in [('battle_visible',1801),('postshop_status',1201),('continue_open197',1201),('save200_coldyes',601)]:
 n='module195_range202_'+source;env=dict(e,CC_LOAD_STATE=str(root/'chrono_private/states'/('module195_'+source+'.state')))
 with open('chrono_private/'+n+'.log','w')as f:subprocess.run(['chrono_private/baseline_cardpersist','chrono_private/diagnostic202/emulator/pcsx_rearmed_libretro.so',str(root/'chrono_private/chrono_module195.cue'),str(frames),'-1','-1','chrono_rebuild/tools/no_input128.txt'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 shutil.copy('/tmp/chrono_runtime/ram.bin','chrono_private/'+n+'.ram');Image.open('/tmp/chrono_runtime/frame_000000.ppm').save('chrono_private/'+n+'.png');print(n,flush=True)
