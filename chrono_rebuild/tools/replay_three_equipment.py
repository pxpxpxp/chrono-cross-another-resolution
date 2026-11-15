"""Real dream-party equipment text, no item injection or edits."""
import os,sys,subprocess
from pathlib import Path
v=sys.argv[1];root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/f'chrono_private/chrono_module{v}.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for src,dst,ctl in [('three_party','three_equip','party_equip_controls.txt'),('three_equip','kid_equip','status_next_controls.txt'),('kid_equip','razzly_equip','status_next_controls.txt')]:
 subprocess.run([sys.executable,'chrono_private/run_field.py',f'module{v}_'+src,f'module{v}_'+dst,'901','chrono_rebuild/tools/'+ctl],env=env,check=True)
