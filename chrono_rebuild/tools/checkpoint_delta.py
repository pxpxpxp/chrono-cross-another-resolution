"""Own source/docs/captures only. Exclude private data and emulator checkout."""
from pathlib import Path
import zipfile,zlib,sys
number=sys.argv[1]
base=zipfile.ZipFile('ChronoCross_AnotherResolution_checkpoint79.zip');old={i.filename:i.CRC for i in base.infolist()}
allowed={'.py','.c','.h','.s','.S','.ld','.sh','.txt','.md','.json','.log','.png','.sha256','.diff','.waypoints','.inc'}
p=Path(f'ChronoCross_AnotherResolution_checkpoint{number}_delta.zip');files=[]
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,6) as z:
 for f in Path('chrono_rebuild').rglob('*'):
  if not f.is_file() or f.suffix not in allowed or any(x in f.parts for x in ['emulator','research','__pycache__','zigcache','.git']):continue
  b=f.read_bytes();name=str(f)
  if old.get(name)==zlib.crc32(b):continue
  z.writestr(name,b);files.append(name)
 z.writestr(f'RESTORE_CHECKPOINT{number}.txt','Restore checkpoint79 full then overlay this cumulative delta. Base Library ID: libfile_fde3_f-62633c2f540c8191b26cdccaa6a3513b_8b3c8b83dce88191b18611daae28ef5a. No intervening deltas needed. Own source/docs/captures only; no game/disc/RAM/font/card/state bytes. Not a releasable patch.')
assert zipfile.ZipFile(p).testzip() is None
print(len(files),p.stat().st_size)
