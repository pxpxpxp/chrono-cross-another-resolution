"""Actual native Controller mutation on a disposable emulator branch, no card saves."""
from pathlib import Path
import os,subprocess,struct,json
p=Path('chrono_private');env=dict(os.environ,CC_TEST_CUE=str((p/'chrono_module128.cue').resolve()));prev='module128_controller_custom';r={}
for suffix,control in [('entry','allocate_confirm.txt'),('remap','controller_circle109.txt'),('restore','controller_select107.txt'),('quit','controller_start107.txt')]:
 dst='module128_map_'+suffix;subprocess.run(['python','chrono_private/run_field.py',prev,dst,'901','chrono_rebuild/tools/'+control],env=env,check=True);b=(p/(dst+'.ram')).read_bytes();r[suffix]={hex(a):hex(struct.unpack_from('<I',b,a)[0]) for a in (0x641a4,0x641ac,0x641a8,0x641b0,0x641c4,0x71c78,0x1f4110)};prev=dst
out=Path('chrono_rebuild/font_audit/controller126');out.mkdir(exist_ok=True);out.joinpath('remap128.json').write_text(json.dumps(r,indent=2));old=json.loads(Path('chrono_rebuild/font_audit/controller109_remap_results.json').read_text())['original'];print('Matches original:',r==old);assert r==old
