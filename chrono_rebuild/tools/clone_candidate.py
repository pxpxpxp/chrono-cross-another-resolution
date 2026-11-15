"""Clone own source with explicit path identifiers only; never replace bare numbers.
Planner source is version-independent and copied byte-for-byte (EDC constants!).
Does not build, copy game bytes, overwrite candidates, or relax any guards.
"""
from pathlib import Path
import sys
old,new=sys.argv[1:];assert old.isdecimal()and new.isdecimal()and old!=new
r=Path('chrono_rebuild/font_audit')
for kind in ['integration','items_helper']:
 src=r/(kind+old);dst=r/(kind+new);dst.mkdir()
 for p in src.iterdir():
  if p.suffix not in ['.c','.h','.S','.ld','.py']or p.name.startswith('rejected'):continue
  s=p.read_text()
  for prefix in ['integration','items_helper','helper','module']:
   s=s.replace(prefix+old,prefix+new)
  (dst/p.name).write_text(s)
p=Path('chrono_rebuild/tools/plan_items_helper'+old+'.py');q=Path('chrono_rebuild/tools/plan_items_helper'+new+'.py');assert not q.exists();q.write_bytes(p.read_bytes());assert q.read_bytes()==p.read_bytes()
print('Own source cloned; no capacity, geometry, glyph, EDC or checksum numeric constants changed.')
