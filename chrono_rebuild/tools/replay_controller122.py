import os,subprocess,sys
from pathlib import Path
root=Path.cwd(); env=dict(os.environ,CC_TEST_CUE=str(root/'chrono_private/chrono_module122.cue'))
def run(src,dst,ctl,n=501):
 subprocess.run([sys.executable,'chrono_private/run_field.py','module122_'+src,'module122_'+dst,str(n),'chrono_rebuild/tools/'+ctl],env=env,check=True)
run('cold_loaded','main','open_party_controls.txt',901)
run('main','customize','party_customize_controls.txt',1001)
run('customize','controller_focus','customize_row4_107.txt')
run('controller_focus','controller_custom','customize_right.txt')
run('controller_custom','controller_field','allocate_confirm.txt')
run('controller_field','controller_battle','customize_right.txt')
run('controller_battle','controller_quit','controller_start107.txt')
run('controller_quit','main_return','allocate_cancel_one.txt')
run('main_return','field_return','allocate_cancel_one.txt')
run('field_return','main_reopen','open_party_controls.txt',901)
subprocess.run([sys.executable,'chrono_rebuild/tools/replay_core_menu_smoke.py','122'],env=env,check=True)
