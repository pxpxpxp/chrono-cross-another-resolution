"""Reach real element options from naturally earned dream party, no inventory edits."""
import os,sys,subprocess
from pathlib import Path
v=sys.argv[1];root=Path.cwd();env=dict(os.environ,CC_TEST_CUE=str(root/f'chrono_private/chrono_module{v}.cue'),CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(root/'chrono_private/cards/module35_native_save1.mcd'))
subprocess.run([sys.executable,'chrono_private/run_field.py','module78_three_party',f'module{v}_element_options','1501','chrono_rebuild/tools/party_elements_options.txt'],env=env,check=True)
