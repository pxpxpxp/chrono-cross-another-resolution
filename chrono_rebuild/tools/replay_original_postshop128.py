"""Independent menu branches from a real controller-earned populated main state."""
import os,sys,subprocess
from pathlib import Path
v=sys.argv[1];root=Path.cwd();env=dict(os.environ,CC_TEST_CUE='/tmp/chrono_input/Chrono Cross (Disc 1).cue',CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for label in ['elements','equip','items','customize','saveload_menu']:
 subprocess.run([sys.executable,'chrono_private/run_field.py',f'original{v}_postshop_main',f'original{v}_populated_{label}','901',f'chrono_rebuild/tools/party_{label}_controls.txt'],env=env,check=True)
# Status back to Main, exit to field, reenter Main. Releasing code must use newbase.
for src,dest,ctl in [('postshop_status','status_back','party_exit_controls.txt'),('status_back','field_again','party_exit_controls.txt'),('field_again','reentered_main','open_party_controls.txt')]:
 subprocess.run([sys.executable,'chrono_private/run_field.py',f'original{v}_'+src,f'original{v}_'+dest,'701','chrono_rebuild/tools/'+ctl],env=env,check=True)
