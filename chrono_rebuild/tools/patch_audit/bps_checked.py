#!/usr/bin/env python3
"""Held research BPS1 delta builder/verifier. No ROM output during verification.
SourceRead/TargetRead/SourceCopy supported; TargetCopy deliberately rejected.
Exact-byte-checked sector index handles shifted images. Literal budget fails closed.
"""
import argparse, hashlib, json, os, struct, zlib
SOURCE_SHA='01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da'
LIMIT=8*1024*1024
BLOCK=65536
def index_key(block):
 # Raw-sector payload index is only a hint; every emitted copy is byte-verified.
 return hashlib.sha256(block[24:2072] if len(block)==2352 else block).digest()[:16]
class Invalid(ValueError): pass
def digest(path,limit=None):
 h=hashlib.sha256();c=0;n=0
 with open(path,'rb') as f:
  while True:
   b=f.read(BLOCK if limit is None else min(BLOCK,limit-n))
   if not b:break
   h.update(b);c=zlib.crc32(b,c);n+=len(b)
   if limit is not None and n==limit:break
 return n,h.hexdigest(),c

def enc(v):
 if v<0:raise Invalid('negative integer')
 b=bytearray()
 while True:
  x=v&127;v>>=7
  if not v:b.append(x|128);return bytes(b)
  b.append(x);v-=1

def dec(f,end):
 v=0;s=1
 for _ in range(10):
  if f.tell()>=end:raise Invalid('truncated varint')
  b=f.read(1)[0];v+=(b&127)*s
  if b&128:return v
  s<<=7;v+=s
 raise Invalid('oversized varint')

def check_manifest(m,source_sha=SOURCE_SHA):
 if m.get('source_sha256')!=source_sha:raise Invalid('unapproved source revision')
 for key in ('source_sha256','target_sha256'):
  v=m.get(key,'')
  if len(v)!=64 or any(c not in '0123456789abcdef' for c in v):raise Invalid('invalid SHA256 manifest')

def build(source,target,patch,m,source_sha=SOURCE_SHA,literal_limit=LIMIT):
 check_manifest(m,source_sha)
 sn,sh,sc=digest(source);tn,th,tc=digest(target)
 if sh!=m['source_sha256'] or th!=m['target_sha256']:raise Invalid('revision SHA mismatch')
 metadata=json.dumps(m,sort_keys=True,separators=(',',':')).encode()
 pc=0;literals=0
 index={}
 with open(source,"rb") as f:
  at=0
  while True:
   block=f.read(2352)
   if not block:break
   index.setdefault(index_key(block),at);at+=len(block)
 try:
  with open(patch,'xb') as out,open(source,'rb') as s,open(target,'rb') as t:
   def put(b):
    nonlocal pc
    out.write(b);pc=zlib.crc32(b,pc)
   put(b'BPS1'+enc(sn)+enc(tn)+enc(len(metadata))+metadata)
   pos=0;relative=0;bias=0
   while True:
    b=t.read(2352)
    if not b:break
    s.seek(pos);a=s.read(len(b));copy=None;base=pos
    if a==b:mode=0
    else:
     candidate=index.get(index_key(b))
     if candidate is not None:
      s.seek(candidate)
      alternative=s.read(len(b))
      if alternative==b:copy=candidate
      elif sum(x==y for x,y in zip(alternative,b))>sum(x==y for x,y in zip(a,b)):a=alternative;base=candidate
     elif bias and 0<=pos+bias<sn:
      s.seek(pos+bias);alternative=s.read(len(b))
      if sum(x==y for x,y in zip(alternative,b))>sum(x==y for x,y in zip(a,b)):a=alternative;base=pos+bias
     mode=2 if copy is not None else 1
     if copy is not None:bias=copy-pos
     elif base!=pos:bias=base-pos
    if mode==1:
     # Emit exact differing runs only, never unchanged bytes as literals.
     i=0
     while i<len(b):
      equal=i<len(a) and a[i]==b[i];j=i+1
      while j<len(b) and (j<len(a) and a[j]==b[j])==equal:j+=1
      length=j-i;runmode=(0 if base==pos else 2) if equal else 1
      put(enc(((length-1)<<2)|runmode))
      if runmode==2:
       delta=base+i-relative;put(enc((abs(delta)<<1)|(delta<0)));relative=base+j
      if not equal:
       literals+=length
       if literals>literal_limit:raise Invalid('literal budget exceeded')
       put(b[i:j])
      i=j
    else:
     put(enc(((len(b)-1)<<2)|mode))
     if mode==2:
      delta=copy-relative;put(enc((abs(delta)<<1)|(delta<0)));relative=copy+len(b)
    pos+=len(b)
   put(struct.pack('<II',sc,tc));out.write(struct.pack('<I',pc))
  result=verify(source,patch,m,source_sha)
  result['literal_bytes']=literals;return result
 except Exception:
  # Never remove a pre-existing path on exclusive-create failure.
  if 'out' in locals():
   try:os.unlink(patch)
   except FileNotFoundError:pass
  raise

def verify(source,patch,m,source_sha=SOURCE_SHA):
 check_manifest(m,source_sha);sn,sh,sc=digest(source)
 if sh!=m['source_sha256']:raise Invalid('wrong source revision')
 pn=os.path.getsize(patch)
 if pn<16:raise Invalid('short patch')
 _,_,crc=digest(patch,pn-4)
 with open(patch,'rb') as p,open(source,'rb') as s:
  p.seek(pn-12);expected_sc,expected_tc,expected_pc=struct.unpack('<III',p.read(12))
  if crc!=expected_pc or sc!=expected_sc:raise Invalid('patch/source CRC mismatch')
  p.seek(0)
  if p.read(4)!=b'BPS1':raise Invalid('not BPS1')
  end=pn-12
  if dec(p,end)!=sn:raise Invalid('source size mismatch')
  tn=dec(p,end);meta=dec(p,end)
  if meta>65536 or p.tell()+meta>end:raise Invalid('invalid metadata')
  try:embedded=json.loads(p.read(meta))
  except (ValueError,UnicodeError):raise Invalid('invalid metadata JSON')
  if embedded!=m:raise Invalid('manifest mismatch')
  h=hashlib.sha256();tc=0;pos=0;relative=0
  while pos<tn:
   command=dec(p,end);mode=command&3;length=(command>>2)+1
   if length>tn-pos:raise Invalid('command exceeds target')
   if mode not in (0,1,2):raise Invalid('unsupported copy command')
   if mode==0:
    if pos+length>sn:raise Invalid('source read out of bounds')
    s.seek(pos);stream=s
   elif mode==2:
    delta=dec(p,end);relative+=-(delta>>1) if delta&1 else delta>>1
    if relative<0 or relative+length>sn:raise Invalid('source copy out of bounds')
    s.seek(relative);stream=s;relative+=length
   else:
    if p.tell()+length>end:raise Invalid('truncated target literal')
    stream=p
   left=length
   while left:
    b=stream.read(min(BLOCK,left))
    if not b:raise Invalid('short command data')
    h.update(b);tc=zlib.crc32(b,tc);left-=len(b)
   pos+=length
  if p.tell()!=end:raise Invalid('trailing commands')
  if tc!=expected_tc or h.hexdigest()!=m['target_sha256']:raise Invalid('target roundtrip CRC/SHA mismatch')
 return {'source_sha256':sh,'target_sha256':h.hexdigest(),'target_bytes':tn,'patch_bytes':pn,'source_crc32':sc,'target_crc32':tc,'patch_crc32':crc,'streamed_roundtrip':True}

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('action',choices=['build','verify']);a.add_argument('--source',required=True);a.add_argument('--patch',required=True);a.add_argument('--manifest',required=True);a.add_argument('--target');v=a.parse_args();m=json.load(open(v.manifest))
 if v.action=='build':
  if not v.target:a.error('--target required')
  result=build(v.source,v.target,v.patch,m)
 else:result=verify(v.source,v.patch,m)
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
