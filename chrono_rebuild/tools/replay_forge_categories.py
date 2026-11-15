"""Native menu-only branches, no material/inventory modification."""
import os,sys,subprocess
from pathlib import Path
v=sys.argv[1];root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/f'chrono_private/chrono_module{v}.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for src,label,ctl in [('equipment_buy','armor_list','choose_second.txt'),('equipment_buy','accessory_list','choose_third.txt'),('equipment_shop','disassemble_menu','choose_second.txt'),('equipment_shop','forge_sell_menu','choose_third.txt')]:
 subprocess.run([sys.executable,'chrono_private/run_field.py',f'module{v}_'+src,f'module{v}_'+label,'701','chrono_rebuild/tools/'+ctl],env=env,check=True)
