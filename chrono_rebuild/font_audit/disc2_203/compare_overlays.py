from pathlib import Path
import struct,hashlib,json
sources=[Path('chrono_private/migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin'),Path('chrono_private/disc2_input/extracted/Chrono Cross (Disc 2).bin')]
targets=[0,4,5,6,7,8,9,38,40,226,2054,2055,2058,2538,2539]
def table(f):
 def sec(n):f.seek(n*2352+24);return f.read(2048)
 w=struct.unpack_from('<6200I',b''.join(sec(n)for n in range(24,37)));last=max(i for i,v in enumerate(w)if v);return w,last

def digest(f,w,i):
 a=w[i]&0x7fffff;z=w[i+1]&0x7fffff;n=(z-a)*2048-(w[i]>>24)*8
 if w[i]&0x800000 or n<=0:return None
 assert n<=128*1024*1024 and z>=a
 f.seek(a*2352);h=hashlib.sha256();remain=n
 for first in range(a,z,128):
  raw=f.read(min(128,z-first)*2352)
  for j in range(0,len(raw),2352):
   assert raw[j+15]==2 and not(raw[j+18]&32),'notForm1file'
   k=min(2048,remain);h.update(raw[j+24:j+24+k]);remain-=k
 assert remain==0;return {'bytes':n,'sha256':h.hexdigest(),'lba':a}
with sources[0].open('rb')as f:
 w,last=table(f);orig={i:digest(f,w,i)for i in targets}
with sources[1].open('rb')as f:
 w,last=table(f);allfiles={};wanted={x['sha256']for x in orig.values()if x}
 for i in range(last):
  d=digest(f,w,i)
  if d:allfiles[i]=d
result={'disc1_selected':orig,'disc2_entries_before_final_sentinel':last,'comparisons':[]}
for i,x in orig.items():
 same=allfiles.get(i);result['comparisons'].append({'disc1_root':i,'bytes':x['bytes'],'same_index_identical':same==x or bool(same and same['sha256']==x['sha256']),'same_index_disc2':same,'disc2_exact_matches':[j for j,d in allfiles.items()if d['sha256']==x['sha256']]})
Path(__file__).with_name('overlay_comparison.json').write_text(json.dumps(result,indent=2));print([(x['disc1_root'],x['same_index_identical'],x['disc2_exact_matches'])for x in result['comparisons']])
