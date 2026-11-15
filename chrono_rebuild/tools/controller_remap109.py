"""Disposable emulator state branch. No card saves; restore defaults afterward."""
from pathlib import Path
import os,subprocess,struct,json
root=Path.cwd();p=root/'chrono_private';result={}
for variant,cue,initial in [('original','/tmp/chrono_input/Chrono Cross (Disc 1).cue','original107_row4_right'),('patched',str(p/'chrono_module108.cue'),'module108_controller_custom')]:
 env=dict(os.environ,CC_TEST_CUE=cue);prev=initial;result[variant]={}
 for suffix,control in [('entry','allocate_confirm.txt'),('remap','controller_circle109.txt'),('restore','controller_select107.txt'),('quit','controller_start107.txt')]:
  dst=f'{variant}109_map_'+suffix;subprocess.run(['python','chrono_private/run_field.py',prev,dst,'901','chrono_rebuild/tools/'+control],check=True,env=env);r=(p/(dst+'.ram')).read_bytes();u=lambda a:struct.unpack_from('<I',r,a)[0];result[variant][suffix]={hex(a):hex(u(a)) for a in (0x641a4,0x641ac,0x641a8,0x641b0,0x641c4,0x71c78,0x1f4110)};prev=dst
Path('chrono_rebuild/font_audit/controller109_remap_results.json').write_text(json.dumps(result,indent=2));assert result['original']==result['patched'];print('Native remap/restore results match original')
