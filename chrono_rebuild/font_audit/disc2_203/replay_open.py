from pathlib import Path
import os,subprocess,shutil
from PIL import Image
root=Path.cwd();env=dict(os.environ)
for k in ['CC_TRANSFORM','CC_GAMEHOOK','CC_RAM_FIXTURE','CC_LOAD_STATE','CC_SAVE_STATE','CC_TEST_CARD_OUT']:env.pop(k,None)
env.update(CC_VIDEO_RANGE_TRACE='1',CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for name,cue in [('original','disc2_input/extracted/Chrono Cross (Disc 2).cue'),('guard','disc2_guard203.cue')]:
 n='disc2_'+name+'_open203'
 with open('chrono_private/'+n+'.log','w')as f:subprocess.run(['chrono_private/baseline_cardpersist','chrono_private/diagnostic202/emulator/pcsx_rearmed_libretro.so',str(root/'chrono_private'/cue),'4301','-1','-1','chrono_rebuild/font_audit/opening197/continue_open.txt'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 shutil.copy('/tmp/chrono_runtime/ram.bin','chrono_private/'+n+'.ram');Image.open('/tmp/chrono_runtime/frame_000000.ppm').save('chrono_private/'+n+'.png');print(n,flush=True)
