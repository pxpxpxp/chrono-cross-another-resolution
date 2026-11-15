"""Native controls only, genuine Bone Items lifecycle. No guest data changes."""
from pathlib import Path
import os,subprocess,sys
root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/'chrono_private/chrono_module152.cue'))
steps=[('bone_retry_items','bone_back_main','allocate_cancel_one.txt'),('bone_back_main','bone_status','items_to_status136.txt'),('bone_status','bone_status_back','allocate_cancel_one.txt'),('bone_status_back','bone_items_again','party_items_controls.txt'),('bone_items_again','bone_back2','allocate_cancel_one.txt'),('bone_back2','bone_exit_field','allocate_cancel_one.txt'),('bone_exit_field','bone_reentered_main','open_party_controls.txt'),('bone_reentered_main','bone_items_reentry','party_items_controls.txt')]
for a,b,c in steps:subprocess.run([sys.executable,'chrono_private/run_field.py','module152_'+a,'module152_'+b,'901','chrono_rebuild/tools/'+c],env=env,check=True)
