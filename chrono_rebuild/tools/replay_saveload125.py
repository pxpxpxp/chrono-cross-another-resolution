"""Read-only native load-menu regression. QA card input only; no output card/save commands."""
from pathlib import Path
import subprocess,os
root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/'chrono_private/chrono_module125.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
def run(src,dst,c,n=901):subprocess.run(['python','chrono_private/run_field.py','module125_'+src,'module125_'+dst,str(n),'chrono_rebuild/tools/'+c],env=env,check=True)
run('main','saveload','party_saveload_menu_controls.txt',1601)
run('saveload','load_slot','saveload_load_select_controls.txt',1201)
run('load_slot','load_entries','allocate_confirm.txt',1501)
run('load_entries','load_confirm','allocate_confirm.txt',901)
run('load_confirm','loaded_field','allocate_confirm.txt',3001)
run('loaded_field','loaded_main','open_party_controls.txt',901)
