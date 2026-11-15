"""Read-only evidence ledger. This is coverage evidence, not a universal proof."""
from pathlib import Path
from collections import Counter
import hashlib,json,re
ROOT=Path('chrono_private')
pattern=re.compile(r'CHRONO_GP1 mode=([0-9a-fA-F]+) pc=([0-9a-fA-F]+) ra=([0-9a-fA-F]+)')
rows=[]; modes=Counter(); violations=[]; initial=[]
for p in sorted(ROOT.glob('module192*.log')):
 data=p.read_bytes(); matches=pattern.findall(data.decode(errors='replace'))
 if not matches:continue
 live=[];bios=[]
 for mode,pc,ra in matches:
  value,address,ret=map(lambda v:int(v,16),(mode,pc,ra))
  # Exactly identified emulator HLE boot event, not arbitrary PC-zero suppression.
  if (value,address,ret)==(0x08000027,0,0xf0001234):bios.append(mode);continue
  live.append(mode);modes[mode]+=1
  if value&0x24:violations.append({'file':p.name,'mode':mode,'pc':pc,'ra':ra})
 rows.append({'file':p.name,'sha256':hashlib.sha256(data).hexdigest(),'game_writes':len(live),'modes':sorted(set(live)),'hle_boot_events':len(bios)})
 initial.extend([p.name]*len(bios))
result={'scope':'Retained Test192 logs only. HLE BIOS boot 08000027 excluded by exact value/PC/RA tuple. Static native interlace capability remains; unvisited paths and hardware not proven. Logs can overlap replayed routes, so write count is not unique gameplay coverage.', 'files':rows,'executed_game_modes':dict(sorted(modes.items())),'executed_game_writes':sum(modes.values()),'game_interlace_or_high_vertical_events':violations,'hle_boot_event_count':len(initial)}
assert rows
out=Path('chrono_rebuild/font_audit/pvm192/current_trace_ledger.json');out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))
raise SystemExit(bool(violations))
