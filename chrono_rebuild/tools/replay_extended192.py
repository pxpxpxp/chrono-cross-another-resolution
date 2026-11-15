"""Additional actual controller/Allocate coverage after baseline169 lifecycle. No guest edits or card writes."""
import os,subprocess,sys
from pathlib import Path
root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/'chrono_private/chrono_module192.cue'))
def run(src,dst,ctl,n=701):subprocess.run([sys.executable,'chrono_private/run_field.py','module192_'+src,'module192_'+dst,str(n),'chrono_rebuild/tools/'+ctl],env=env,check=True)
run('more_customize','controller_focus','customize_row4_107.txt')
run('controller_focus','controller_custom','customize_right.txt')
run('controller_custom','controller_field','allocate_confirm.txt')
run('controller_field','controller_battle','customize_right.txt')
run('controller_battle','controller_quit','controller_start107.txt')
run('bone_reentered_main','allocate_actual','elements_allocate_native_controls.txt',2201)
run('allocate_actual','allocate_cancelled','allocate_cancel_one.txt')
