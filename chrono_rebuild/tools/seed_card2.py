#!/usr/bin/env python3
"""Copy an authorized QA memory card to a fresh isolated slot2 run directory."""
import argparse, hashlib, json, os, pathlib, stat, tempfile
p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);a=p.parse_args()
root=pathlib.Path('chrono_private/card2_runs');root.mkdir(mode=0o700,parents=True,exist_ok=True)
if root.is_symlink() or root.resolve()!=pathlib.Path.cwd().resolve()/root:raise SystemExit('unsafe run root')
fd=os.open(a.source,os.O_RDONLY|os.O_NOFOLLOW)
with os.fdopen(fd,'rb') as f:
 st=os.fstat(f.fileno())
 if not stat.S_ISREG(st.st_mode) or st.st_size!=131072:raise SystemExit('expected raw 131072-byte QA card')
 data=f.read(131073)
if len(data)!=131072 or data[:2]!=b'MC':raise SystemExit('invalid raw card signature/size')
d=pathlib.Path(tempfile.mkdtemp(prefix='run-',dir=root.resolve()));os.chmod(d,0o700)
f=os.open(d/'pcsx-card2.mcd',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(f,'wb') as o:o.write(data);o.flush();os.fsync(o.fileno())
meta={'purpose':'disposable slot2 QA copy; never original card','sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
(d/'seed.json').write_text(json.dumps(meta,indent=2)+'\n');os.chmod(d/'seed.json',0o600)
print(d)
