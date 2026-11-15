"""Reproduce cold native save then cold reload on an exclusively-created QA copy.
Requires private inputs and harness; not a release/build tool.
"""
from pathlib import Path
import os,subprocess,hashlib
root=Path.cwd();card=root/'chrono_private/cards/module35_native_save1.mcd';out=root/'chrono_private/cards/module195_save200_replay.mcd'
assert not out.exists()
assert hashlib.sha256(card.read_bytes()).hexdigest()=='b1503dbca897a1ee7ed2172725f39209c2bf5fa471da6738d2c69a32b15b38bd'
env=dict(os.environ)
for k in ['CC_TRANSFORM','CC_GAMEHOOK','CC_RAM_FIXTURE','CC_LOAD_STATE','CC_SAVE_STATE','CC_TEST_CARD_OUT']:env.pop(k,None)
env.update(CC_TEST_MEMCARD1='1',CC_TEST_CARD_IN=str(card),CC_TEST_CARD_OUT=str(out))
cmd=['chrono_private/baseline_cardpersist','chrono_rebuild/emulator/pcsx_rearmed_libretro.so',str(root/'chrono_private/chrono_module195.cue')]
with open('chrono_private/save200_replay_save.log','w')as log:subprocess.run(cmd+['16001','-1','-1','chrono_rebuild/font_audit/save200/cold_save_yes.txt'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
assert out.is_file() and len(out.read_bytes())==131072 and out.read_bytes()!=card.read_bytes()
env.pop('CC_TEST_CARD_OUT');env['CC_TEST_CARD_IN']=str(out)
with open('chrono_private/save200_replay_load.log','w')as log:subprocess.run(cmd+['6501','-1','-1','chrono_rebuild/tools/cold_native_load_controls.txt'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
assert hashlib.sha256(card.read_bytes()).hexdigest()=='b1503dbca897a1ee7ed2172725f39209c2bf5fa471da6738d2c69a32b15b38bd'
print('Runs completed; inspect actual captures/state and guard identities before claiming validation.')
