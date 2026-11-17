import pathlib,json,gzip,struct,hashlib,os,sys
ROOT=pathlib.Path.cwd(); ARC=ROOT/'overnight_recovery/chrono_image_archive'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def reconstruct(base,patch):
 with open(base,'rb') as b,gzip.open(patch,'rb') as p:
  assert p.read(8)==b'CCDELTA1'
  size,=struct.unpack('<Q',p.read(8)); off=0
  rec=p.read(12)
  while off<size:
   chunk=b.read(min(65536,size-off)); assert chunk
   if rec:
    ro,n=struct.unpack('<QI',rec)
    assert ro>=off
    if ro==off:
     assert n==len(chunk); chunk=p.read(n);assert len(chunk)==n
     rec=p.read(12)
   yield chunk;off+=len(chunk)
  assert not rec and not p.read(1)
if sys.argv[1]=='restore':
 meta=json.loads(pathlib.Path(sys.argv[2]).read_text());base=ROOT/meta['base'];patch=ROOT/meta['patch'];out=pathlib.Path(sys.argv[3]);assert sha(base)==meta['base_sha256'];assert sha(patch)==meta['patch_sha256']
 with open(out,'xb') as f:
  for b in reconstruct(base,patch):f.write(b)
 assert sha(out)==meta['target_sha256'];print('Restored verified',out);sys.exit()
for num in [219,220,221,222,223,224,226,228,229,230,231,234,235,236,237,238,240,243]:
 for target in sorted((ROOT/f'overnight_recovery/chrono_candidate{num}').glob(f'chrono_rebuild/chrono_private/typography{num}/ChronoCross_Typography{num}_Disc?.bin')):
  if target.is_symlink():continue
  disc=target.stem[-1];base=ROOT/f'overnight_recovery/chrono_inputs/test206/ChronoCross_AnotherResolution_Test206_Disc{disc}.bin'; assert target.stat().st_size==base.stat().st_size
  st=target.stat();patch=ARC/(target.name+'.ccdelta.gz');meta_path=ARC/(target.name+'.json');assert not patch.exists()
  with open(base,'rb') as b,open(target,'rb') as t,gzip.open(patch,'wb',compresslevel=9) as p:
   p.write(b'CCDELTA1'+struct.pack('<Q',st.st_size));off=0
   while True:
    tb=t.read(65536);bb=b.read(65536)
    if not tb:break
    if tb!=bb:p.write(struct.pack('<QI',off,len(tb))+tb)
    off+=len(tb)
  h=hashlib.sha256();count=0
  with open(target,'rb') as t:
   for data in reconstruct(base,patch):
    assert data==t.read(len(data)), 'byte comparison failed';h.update(data);count+=len(data)
   assert not t.read(1)
  assert count==st.st_size
  cur=target.stat();assert (cur.st_size,cur.st_mtime_ns,cur.st_ino)==(st.st_size,st.st_mtime_ns,st.st_ino)
  meta=dict(target=str(target.relative_to(ROOT)),base=str(base.relative_to(ROOT)),patch=str(patch.relative_to(ROOT)),base_sha256=sha(base),target_sha256=h.hexdigest(),patch_sha256=sha(patch),size=st.st_size,verification='stream reconstruction compared byte-for-byte with original; SHA256 recorded',removed=False)
  meta_path.write_text(json.dumps(meta,indent=2)+'\n')
  # Authorized redundant intermediate removal only after equivalent reconstruction verified.
  target.unlink();meta['removed']=True;meta_path.write_text(json.dumps(meta,indent=2)+'\n')
  print('VERIFIED_REMOVED',target.name,st.st_size,patch.stat().st_size,flush=True)
