"""Throwaway equip/unequip regression, not natural acquisition; no Save commands."""
import subprocess,os,sys
from pathlib import Path
prefix,src,cue=sys.argv[1:];env=dict(os.environ,CC_TEST_CUE=str(Path(cue).resolve()))
steps=[('equip','party_equip_controls.txt'),('accessory','accessory_select_fixture_controls.txt'),('leftslot','down_once118.txt'),('rightlist','allocate_confirm.txt'),('preview','down_once118.txt'),('commit','allocate_confirm.txt'),('remove_list','allocate_confirm.txt'),('removed','allocate_confirm.txt')]
for i,(dst,ctl) in enumerate(steps):
 e=dict(env)
 if i==0:e['CC_RAM_FIXTURE']=str(Path('chrono_rebuild/tools/equip_mutation_fixture118.txt').resolve())
 out=prefix+'_'+dst
 subprocess.run([sys.executable,'chrono_private/run_field.py',src,out,'901' if i==0 else '601','chrono_rebuild/tools/'+ctl],env=e,check=True);src=out
