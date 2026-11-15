from pathlib import Path
import os,subprocess,shutil,hashlib,json
from PIL import Image
root=Path.cwd();env=dict(os.environ)
for k in ['CC_TRANSFORM','CC_GAMEHOOK','CC_RAM_FIXTURE','CC_LOAD_STATE','CC_SAVE_STATE','CC_TEST_CARD_OUT']:env.pop(k,None)
env.update(CC_VIDEO_RANGE_TRACE='1',CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'),CC_SWAP_FRAME='7600')
rows=[]
for name,source,target in [('original','disc2_input/extracted/Chrono Cross (Disc 2).cue','migrated_tmp/chrono_input/Chrono Cross (Disc 1).cue'),('candidate','disc2_module204.cue','chrono_module195.cue')]:
 n='disc2_'+name+'_swap205';e=dict(env,CC_SWAP_PATH=str(root/'chrono_private'/target))
 with open('chrono_private/'+n+'.log','w')as f:subprocess.run(['chrono_private/baseline_disk_swap205','chrono_private/diagnostic202/emulator/pcsx_rearmed_libretro.so',str(root/'chrono_private'/source),'12001','-1','-1','chrono_rebuild/tools/cold_native_load_controls.txt'],env=e,stdout=f,stderr=subprocess.STDOUT,check=True)
 shutil.copy('/tmp/chrono_runtime/ram.bin','chrono_private/'+n+'.ram');Image.open('/tmp/chrono_runtime/frame_000000.ppm').save('chrono_private/'+n+'.png');print(n,flush=True)
 rows.append({'name':n,'cue_before':source,'cue_after':target,'swap_frame':7600,'frames':12001,'exit_success':True})
Path(__file__).with_name('runs.json').write_text(json.dumps(rows,indent=2))
