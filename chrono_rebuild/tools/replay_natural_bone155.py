"""Ordinary inputs and guarded native-mesh navigation. No guest RAM/card writes."""
from pathlib import Path
import os,subprocess,sys
prefix=sys.argv[1];root=Path.cwd();original=prefix.startswith('original');env=dict(os.environ,CC_TEST_CUE='/tmp/chrono_input/Chrono Cross (Disc 1).cue' if original else str(root/'chrono_private/chrono_module155.cue'));src=prefix+'_field_again' if original else prefix+'_allocate_field'
def run(suffix,ctl,n=901,nav=None,scene=None,tol=45):
 global src
 dst=prefix+'_'+suffix;e=dict(env)
 if nav:e.update(CC_NAV_PATH=str(root/'chrono_rebuild/font_audit/natural_key_items'/nav),CC_NAV_SCENE=str(scene),CC_NAV_TOLERANCE=str(tol))
 subprocess.run([sys.executable,'chrono_private/run_field.py',src,dst,str(n),'chrono_rebuild/tools/'+ctl],env=e,check=True);src=dst
run('bone_route_start','arni_restaurant_east128.txt',401)
run('bone_restaurant','no_input128.txt',2401,'restaurant_native.waypoints',27)
run('bone_counter','no_input128.txt',3001,'backroom_native.waypoints',39)
run('bone_escape','restaurant_back_left128.txt',401)
run('bone_door','no_input128.txt',3001,'backroom_detour_native.waypoints',39,16)
run('bone_room','allocate_confirm.txt',1501)
run('bone_approach','bed_side128.txt')
run('bone_award','bed_left_edge128.txt')
run('bone_dismiss','allocate_confirm.txt')
run('bone_main','open_party_controls.txt')
run('bone_items','party_items_controls.txt')
