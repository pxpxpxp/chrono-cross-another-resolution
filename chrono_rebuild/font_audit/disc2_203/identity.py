from pathlib import Path
import struct,json,hashlib
p=Path('chrono_private/disc2_input/extracted/Chrono Cross (Disc 2).bin');out=Path('chrono_private/disc2_input/exe');out.mkdir(exist_ok=True)
with p.open('rb') as f:
 def read(lba,n):
  f.seek(lba*2352);raw=f.read(((n+2047)//2048)*2352);return b''.join(raw[i+24:i+2072]for i in range(0,len(raw),2352))[:n]
 pvd=read(16,2048);assert pvd[1:6]==b'CD001';r=pvd[156:190];root=read(struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]);files=[];i=0
 while i<len(root):
  n=root[i]
  if not n:i=(i//2048+1)*2048;continue
  d=root[i:i+n];i+=n;name=d[33:33+d[32]].decode('ascii',errors='replace');lba=struct.unpack_from('<I',d,2)[0];size=struct.unpack_from('<I',d,10)[0];row=dict(name=name,lba=lba,size=size,flags=d[25]);files.append(row)
  if name.startswith(('SLUS','SYSTEM')):
   b=read(lba,size);(out/name.split(';')[0]).write_bytes(b);row['sha256']=hashlib.sha256(b).hexdigest()
res=dict(bin_sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),volume=pvd[40:72].decode().strip(),files=files,cue=p.with_suffix('.cue').read_text());Path(__file__).with_name('identity.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
