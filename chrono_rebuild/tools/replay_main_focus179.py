"""Native controls only: inspect each real menu focus from cold natural three-party state."""
import os,subprocess,sys
from pathlib import Path
root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/'chrono_private/chrono_module179.cue'))
a='three_party_ready'
for name in ['elements','equip','items','customize','saveload']:
 b='main_focus_'+name
 subprocess.run([sys.executable,'chrono_private/run_field.py','module179_'+a,'module179_'+b,'601','chrono_rebuild/tools/menu_down_once.txt'],env=env,check=True)
 a=b
