"""Read-only exact loaded-code and owner verification; no screenshot parity inference."""
from pathlib import Path
import json,struct,subprocess,sys
v,kind=sys.argv[1:3];capacity=int(sys.argv[3],0)if len(sys.argv)>3 else 0x8000;assert capacity in(0x8000,0xa000);assert v.isdecimal() and kind in ('focus','extended')
scenes=['three_party_ready']+['main_focus_'+s for s in ('elements','equip','items','customize','saveload')] if kind=='focus' else ['controller_field','controller_battle','controller_quit','allocate_actual','allocate_cancelled']
n=len(Path(f'chrono_private/helper{v}/helper.bin').read_bytes());out={}
for scene in scenes:
 ram=f'chrono_private/module{v}_{scene}.ram';r=Path(ram).read_bytes();assert len(r)==0x200000
 end=struct.unpack_from('<I',r,0x18e200)[0];assert end==0x8018e208+capacity and n<=capacity
 assert not any(r[0x18e208+n:end&0x1fffff])
 d={'native_end':hex(end),'zero_tail':True,'last_completed_packet_bytes':struct.unpack_from('<I',r,0x18e104)[0]}
 assert d['last_completed_packet_bytes']<=0x13000
 for key,elf in [('main',f'integration{v}/main.elf'),('helper',f'helper{v}/helper.elf')]:d[key]=json.loads(subprocess.check_output(['python','chrono_rebuild/tools/verify_loaded_module.py','chrono_private/'+elf,ram]))
 out[scene]=d
out['scope']='Exact code, ownership, tail and completed packet budget only; RAM capture may be in a subsequent prepare phase. Not visual parity/hardware proof.'
Path(f'chrono_rebuild/font_audit/integration{v}/{kind}_runtime.json').write_text(json.dumps(out,indent=2));print(v,kind,len(scenes),'scenes verified')
