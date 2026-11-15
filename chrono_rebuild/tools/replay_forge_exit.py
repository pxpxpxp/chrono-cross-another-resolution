"""Repeated native Blacksmith cancellation followed by party/reentry."""
import os,sys,subprocess
from pathlib import Path
v=sys.argv[1];root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/f'chrono_private/chrono_module{v}.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
src='weapon_list'
for label,ctl in [('forge_back1','party_exit_controls.txt'),('forge_back2','party_exit_controls.txt'),('forge_back3','party_exit_controls.txt'),('forge_back4','party_exit_controls.txt'),('forge_departed','arni_leave_forge.txt'),('forge_main','open_party_controls.txt'),('forge_status','party_status_controls.txt'),('forge_status_back','party_exit_controls.txt'),('forge_field','party_exit_controls.txt'),('forge_reentered','open_party_controls.txt')]:
 subprocess.run([sys.executable,'chrono_private/run_field.py',f'module{v}_'+src,f'module{v}_'+label,'501','chrono_rebuild/tools/'+ctl],env=env,check=True);src=label
