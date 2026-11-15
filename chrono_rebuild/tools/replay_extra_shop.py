"""Controller-only independent merchant branches; never edits inventory."""
import os,sys,subprocess
from pathlib import Path
v=sys.argv[1];root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/f'chrono_private/chrono_module{v}.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
for src,dst,ctl in [('shop_choice','equipment_dialogue','arni_shop_equipment.txt'),('equipment_dialogue','equipment_shop','submenu_confirm_controls.txt'),('equipment_shop','equipment_buy','submenu_confirm_controls.txt'),('shop_purchased','element_sell','arni_shop_sell.txt'),('element_sell','element_sell_list','submenu_confirm_controls.txt')]:
 subprocess.run([sys.executable,'chrono_private/run_field.py',f'module{v}_'+src,f'module{v}_'+dst,'701','chrono_rebuild/tools/'+ctl],env=env,check=True)
