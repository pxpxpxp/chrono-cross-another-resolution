from pathlib import Path
import subprocess,os
root=Path.cwd();e=dict(os.environ)
for k in ['CC_TRANSFORM','CC_GAMEHOOK','CC_RAM_FIXTURE','CC_TEST_CARD_OUT']:e.pop(k,None)
e.update(CC_TEST_CUE=str(root/'chrono_private/chrono_module195.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for src,dst,control in [('continue_open197','slot2_empty199','slot2'),('slot2_empty199','slot1_return199','slot1_back')]:subprocess.run(['python','chrono_private/run_field.py','module195_'+src,'module195_'+dst,'1501','chrono_rebuild/font_audit/lifecycle199/'+control+'.txt'],env=e,check=True)
