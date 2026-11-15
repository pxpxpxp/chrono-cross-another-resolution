#!/usr/bin/env python3
"""Read-only Mode2/2352 ISO9660 root and PS-X EXE extractor."""
import argparse,hashlib,json,struct
from pathlib import Path

def sector(f,lba):
 f.seek(lba*2352); b=f.read(2352)
 if len(b)!=2352 or b[:12]!=b'\x00'+b'\xff'*10+b'\x00' or b[15]!=2: raise ValueError('Not Mode2 raw sector')
 return b[24:2072]
def extent(f,lba,n):
 return b''.join(sector(f,lba+i) for i in range((n+2047)//2048))[:n]
def records(b):
 p=0
 while p<len(b):
  n=b[p]
  if not n:p=(p//2048+1)*2048;continue
  r=b[p:p+n]
  if n<34:raise ValueError('Invalid directory')
  yield {'name':r[33:33+r[32]].decode('ascii','replace'),'lba':int.from_bytes(r[2:6],'little'),'size':int.from_bytes(r[10:14],'little'),'flags':r[25]}
  p+=n
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('bin',type=Path);a.add_argument('--output',type=Path,required=True);args=a.parse_args();args.output.mkdir(parents=True,exist_ok=True)
 h=hashlib.sha256()
 with args.bin.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
  p=sector(f,16)
  if p[1:6]!=b'CD001':raise ValueError('Not ISO9660')
  r=p[156:190];lba=int.from_bytes(r[2:6],'little');n=int.from_bytes(r[10:14],'little');entries=list(records(extent(f,lba,n)))
  for e in entries:
   if e['name'].startswith(('SYSTEM.CNF','SLUS','SLPS')):
    name=e['name'].split(';')[0];data=extent(f,e['lba'],e['size']);(args.output/name).write_bytes(data);e['sha256']=hashlib.sha256(data).hexdigest()
 print(json.dumps({'bin_sha256':h.hexdigest(),'entries':entries},indent=2))
