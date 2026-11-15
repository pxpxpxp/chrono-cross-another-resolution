from pathlib import Path
import os,subprocess,shutil
from PIL import Image
root=Path.cwd();env=dict(os.environ)
for k in ['CC_TRANSFORM','CC_GAMEHOOK','CC_RAM_FIXTURE','CC_LOAD_STATE','CC_SAVE_STATE','CC_TEST_CARD_OUT']:env.pop(k,None)
env.update(CC_TEST_CUE=str(root/'chrono_private/chrono_module195.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
name='module195_continue_open197';e=dict(env,CC_SAVE_STATE=str(root/'chrono_private/states'/f'{name}.state'))
with open('chrono_private/'+name+'.log','w') as f:subprocess.run(['chrono_private/baseline_cardpersist','chrono_rebuild/emulator/pcsx_rearmed_libretro.so',env['CC_TEST_CUE'],'4301','-1','-1','chrono_rebuild/font_audit/opening197/continue_open.txt'],env=e,stdout=f,stderr=subprocess.STDOUT,check=True)
shutil.copy('/tmp/chrono_runtime/ram.bin','chrono_private/'+name+'.ram');Image.open('/tmp/chrono_runtime/frame_000000.ppm').save('chrono_private/'+name+'.png')
subprocess.run(['python','chrono_private/run_field.py',name,'module195_continue_cancel_newgame197','1201','chrono_rebuild/font_audit/opening197/cancel_newgame.txt'],env=env,check=True)
