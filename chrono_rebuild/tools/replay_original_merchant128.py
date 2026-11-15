"""Controller-only regression route from genuine cold card load. Private state I/O."""
import os,sys,subprocess
from pathlib import Path
version=sys.argv[1];prefix='original128';root=Path.cwd();env=dict(os.environ,CC_TEST_CUE='/tmp/chrono_input/Chrono Cross (Disc 1).cue',CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
steps=[('southeast_probe',501,'worldmap_southeast_probe.txt'),('vendor_probe',501,'arni_vendor_probe.txt'),('vendor_approach',601,'arni_vendor_approach.txt'),('counter_talk',501,'arni_counter_talk.txt'),('counter_talk2',501,'arni_counter_talk.txt'),('shop_probe',501,'arni_counter_right_talk.txt'),('shop_front',701,'arni_counter_front.txt'),('vendor_dialogue',601,'arni_vendor_talk.txt'),('shop_choice',501,'arni_shop_open.txt'),('element_shop',801,'arni_shop_elements.txt'),('shop_list',1001,'submenu_confirm_controls.txt'),('shop_buy',501,'submenu_confirm_controls.txt'),('shop_quantity',501,'submenu_confirm_controls.txt'),('shop_purchased',501,'submenu_confirm_controls.txt'),('fireball_purchase',701,'arni_buy_fireball.txt'),('shop_exited',901,'arni_shop_exit.txt'),('postshop_main',501,'open_party_controls.txt'),('postshop_status',601,'party_status_controls.txt')]
source='original_cold_native_loaded'
for suffix,frames,script in steps:
 dest=prefix+'_'+suffix
 subprocess.run([sys.executable,'chrono_private/run_field.py',source,dest,str(frames),'chrono_rebuild/tools/'+script],env=env,check=True)
 print(dest,flush=True);source=dest
