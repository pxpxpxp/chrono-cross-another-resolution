from pathlib import Path
import hashlib,struct,json
paths=[Path('chrono_private/migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin'),Path('chrono_private/chrono_module195.bin'),Path('chrono_private/disc2_input/extracted/Chrono Cross (Disc 2).bin')]
def table(f):
 def sec(i):f.seek(i*2352+24);return f.read(2048)
 w=struct.unpack_from('<6200I',b''.join(sec(i)for i in range(24,37)));last=max(i for i,x in enumerate(w)if x);return w,last

def digest(f,w,i):
 a=w[i]&0x7fffff;z=w[i+1]&0x7fffff;n=(z-a)*2048-(w[i]>>24)*8
 if w[i]&0x800000 or n<=0:return None
 assert z>=a
 f.seek(a*2352);h=hashlib.sha256();remain=n
 for q in range(a,z,128):
  raw=f.read(min(128,z-q)*2352)
  for j in range(0,len(raw),2352):
   assert raw[j+15]==2 and not raw[j+18]&32
   k=min(2048,remain);h.update(raw[j+24:j+24+k]);remain-=k
 assert remain==0;return {'lba':a,'end_lba':z,'bytes':n,'sha256':h.hexdigest(),'table_word':hex(w[i])}
fs=[p.open('rb')for p in paths];tables=[table(f)for f in fs];changed=[];same=0;added=[]
for i in range(tables[1][1]):
 a=digest(fs[0],tables[0][0],i)if i<tables[0][1]else None;b=digest(fs[1],tables[1][0],i)
 if a and b and a['sha256']==b['sha256']:same+=1;continue
 if a or b:
  d=digest(fs[2],tables[2][0],i)if i<tables[2][1]else None
  (changed if a else added).append({'root':i,'disc1_original':a,'disc1_195':b,'disc2_original':d,'disc2_matches_original':bool(a and d and a['sha256']==d['sha256'])})
r={'discs':[{'path':str(p),'sectors':p.stat().st_size//2352,'last_nonzero_table_index':t[1],'last_table_word':hex(t[0][t[1]])}for p,t in zip(paths,tables)],'unchanged_native_files':same,'changed_native_files':changed,'added_files':added,'table_tail':{str(j):[hex(x)for x in t[0][6054:6070]]for j,t in enumerate(tables)}}
Path(__file__).with_name('changed_roots.json').write_text(json.dumps(r,indent=2));print('changed',[x['root']for x in changed],'added',[x['root']for x in added],'originalD2matches',all(x['disc2_matches_original']for x in changed))
