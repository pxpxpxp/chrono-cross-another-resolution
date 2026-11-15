"""Natural three-party navigation; no guest RAM/card mutations. Run only after other emulator jobs finish."""
import os, subprocess, sys
from pathlib import Path
root=Path.cwd()
env=dict(os.environ,CC_TEST_CUE=str(root/'chrono_private/chrono_module169.cue'))
steps=[('three_party_ready','three_status','party_status_controls.txt'),('three_status','three_status_back','allocate_cancel_one.txt'),('three_status_back','three_equip','party_equip_controls.txt'),('three_equip','three_equip_back','allocate_cancel_one.txt'),('three_party_ready','three_elements','party_elements_controls.txt'),('three_elements','three_elements_back','allocate_cancel_one.txt')]
for src,dst,ctl in steps:
 subprocess.run([sys.executable,'chrono_private/run_field.py','module169_'+src,'module169_'+dst,'901','chrono_rebuild/tools/'+ctl],env=env,check=True)
