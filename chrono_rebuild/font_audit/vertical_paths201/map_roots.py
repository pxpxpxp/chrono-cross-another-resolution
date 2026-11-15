from pathlib import Path
import struct,json
f=Path('chrono_private/migrated_tmp/chrono_input/Chrono Cross (Disc 1).bin').open('rb')
def sec(n):f.seek(n*2352+24);return f.read(2048)
w=struct.unpack_from('<6200I',b''.join(sec(n)for n in range(24,37)));roots={}
for root in(38,226):
 a=w[root]&0x7fffff;z=w[root+1]&0x7fffff;roots[root]=b''.join(sec(n)for n in range(a,z))[:(z-a)*2048-(w[root]>>24)*8]
paths=sorted(set(Path('chrono_private').glob('module195*.ram'))|set(Path('chrono_private').glob('module192*.ram'))|set(Path('chrono_private').glob('module166*.ram'))|set(Path('chrono_private').glob('original165*.ram'))|set(Path('chrono_private').glob('module161_newgame_name.ram'))|set(Path('chrono_private').glob('module50_newgame_name.ram')))
results=[]
for p in paths:
 if p.stat().st_size!=0x200000:continue
 b=p.read_bytes()
 for root,data in roots.items():
  hits={}
  for off in(0x200,0x300,0x500):
   pat=data[off:off+48]
   if len(pat)!=48 or len(set(pat))<8:continue
   pos=0
   while True:
    pos=b.find(pat,pos)
    if pos<0:break
    if pos%4==0:hits.setdefault(pos-off,[]).append(off)
    pos+=1
  for base,anchors in hits.items():
   if len(anchors)<2:continue
   results.append({'snapshot':p.name,'root':root,'base':hex(0x80000000+base),'exact48byte_anchors':list(map(hex,anchors)),'whole_root_exact':base>=0 and b[base:base+len(data)]==data,'root_bytes':len(data)})
Path(__file__).with_name('root_mapping.json').write_text(json.dumps({'snapshots_scanned':len(paths),'results':results,'limits':'Multiple byte anchors establish loaded code identity, not execution of every branch. Patched or relocated anchors may be missed.'},indent=2));print('scanned',len(paths),'matches',len(results));print([(x['snapshot'],x['root'],x['base'])for x in results])
