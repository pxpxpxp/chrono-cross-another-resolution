"""Actual isolated state branch tests, no card writes; original vs107."""
import os,subprocess,json,struct
from pathlib import Path
root=Path.cwd();p=root/'chrono_private';out={}
for variant,cue,initial in [('original','/tmp/chrono_input/Chrono Cross (Disc 1).cue','original100_customize'),('patched',str(p/'chrono_module107.cue'),'module107_customize')]:
 out[variant]={}
 for row in (2,3,4,5):
  ctl=root/f'chrono_rebuild/tools/customize_row{row}_107.txt';ctl.write_text(''.join(f'{100+i*100} 10 5\n' for i in range(row)))
  stem=f'{variant}107_row{row}';env=dict(os.environ,CC_TEST_CUE=cue)
  prev=initial
  for suffix,frames,control in [('focus',row*100+401,str(ctl)),('right',701,'chrono_rebuild/tools/customize_right.txt'),('left',701,'chrono_rebuild/tools/customize_left.txt')]:
   dst=stem+'_'+suffix;subprocess.run(['python','chrono_private/run_field.py',prev,dst,str(frames),control],check=True,env=env)
   r=(p/(dst+'.ram')).read_bytes();u=lambda a:struct.unpack_from('<I',r,a)[0]
   out[variant].setdefault(str(row),{})[suffix]={'row':u(0x1f4130),'substate':u(0x1f4110),'settings':hex(u(0x71c78))};prev=dst
Path('chrono_rebuild/font_audit/customize107_toggle_results.json').write_text(json.dumps(out,indent=2))
assert out['original']==out['patched'], 'Native settings mismatch'
print('Original and107 settings transitions identical')
