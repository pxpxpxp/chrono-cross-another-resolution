"""All retained command submissions, including one-write mode runs; not frame sampling."""
from pathlib import Path
import re,json,hashlib
rows=[]
for name in ['module195_continue_open197','module195_continue_cancel_newgame197','module195_newgame_prompt','module195_default_name','module195_attract','module195_soft_reset_verified','original195_attract_retry','original197_continue_open']:
 p=Path('chrono_private')/(name+'.log')
 if not p.exists():continue
 runs=[];boot=0
 for m,pc,ra in re.findall(r'CHRONO_GP1 mode=(\w+) pc=(\w+) ra=(\w+)',p.read_text()):
  if tuple(int(v,16)for v in (m,pc,ra))==(0x08000027,0,0xf0001234):boot+=1;continue
  if runs and runs[-1]['mode']==m:runs[-1]['submissions']+=1
  else:runs.append({'mode':m,'submissions':1,'first_pc':pc,'interlace_bit':bool(int(m,16)&32),'vertical_high_bit':bool(int(m,16)&4)})
 rows.append({'run':name,'log_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'boot_init_excluded':boot,'mode_runs':runs,'any_interlace':any(x['interlace_bit']for x in runs)})
Path('chrono_rebuild/font_audit/opening197/mode_runs.json').write_text(json.dumps({'scope':'All diagnostic GP1(08) submissions in these retained runs. Does not detect unlogged emulator/hardware events; initialization excluded by exacttuple; state replay noted viaPC. No equivalence betweenwritecounts andframecounts.','runs':rows},indent=2));print([(x['run'],x['any_interlace'],len(x['mode_runs']))for x in rows])
