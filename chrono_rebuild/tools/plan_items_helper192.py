#!/usr/bin/env python3
"""Read-only revision/extent planner for separate Items helper. No patch writer.
Native EDC algorithm follows libchdr/MAME cdrom.c (Aaron Giles,BSD-3-Clause).
Does not authorize execution or prove runtime allocation ownership.
"""
from pathlib import Path
import argparse,hashlib,struct,json,ctypes
S=2352;P=2048;MASK=0x7fffff

def manifest(data):
 assert 16<=len(data)<=40960 and len(data)%8==0,'helper length'
 magic,abi,n,entry=struct.unpack_from('<4I',data)
 assert magic==0x49544831 and abi==1 and n==len(data),'helper identity/header'
 assert 16<=entry<n and entry%4==0,'helper entry'
 h=2166136261
 for x in data:h=((h^x)*16777619)&0xffffffff
 return {'bytes':n,'entry':entry,'checksum':h,'sha256':hashlib.sha256(data).hexdigest()}

def table_plan(table,total,n):
 assert len(table)>=6200*4
 w=struct.unpack_from('<6200I',table)
 assert w[6060]==(32<<24)|313062,'party extent/length mismatch'
 assert w[6061]==(32<<24)|313070,'shop extent/length mismatch'
 assert w[6062]==0x800000|313078 and not any(w[6063:]),'helper slot not unused sentinel'
 count=(n+P-1)//P;pad=count*P-n
 assert 0<count<=20 and pad%8==0 and pad//8<256
 assert 313078+count<total
 return {'root':6062,'local_id':6025,'lba':313078,'sectors':count,'padding':pad,'table_word':313078|((pad//8)<<24),'new_sentinel':0x800000|(313078+count)}

def inspect(source,expected,data):
 m=manifest(data)
 with source.open('rb')as f:
  assert hashlib.file_digest(f,'sha256').hexdigest()==expected,'source SHA mismatch'
  size=source.stat().st_size;assert size%S==0;total=size//S
  lib=ctypes.CDLL('/tmp/chrono_ecc.so');lib.ecc_verify.argtypes=[ctypes.c_void_p]
  lut=[]
  for i in range(256):
   x=i
   for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
   lut.append(x)
  def sector(n):
   assert 0<=n<total;f.seek(n*S);s=bytearray(f.read(S));assert len(s)==S
   assert s[15]==2 and not(s[18]&0x20) and s[16:20]==s[20:24]
   edc=0
   for x in s[16:2072]:edc=(edc>>8)^lut[(edc^x)&255]
   assert struct.unpack_from('<I',s,2072)[0]==edc and lib.ecc_verify((ctypes.c_ubyte*S).from_buffer(s)),'source EDC/ECC failure'
   return s[24:2072]
  table=b''.join(sector(i)for i in range(24,37));p=table_plan(table,total,m['bytes'])
  for n in range(p['lba'],p['lba']+p['sectors']):assert not any(sector(n)),'helper trailer occupied'
 return {'status':'read-only storage plan, not executable patch','source_sha256':expected,'module':m,'storage':p,'validated_edc_ecc':True,'moved_sectors':0,'runtime_ownership_proven':False}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('module',type=Path);a.add_argument('--source-sha256',required=True);a.add_argument('--report',type=Path,required=True);v=a.parse_args()
 p=inspect(v.source,v.source_sha256,v.module.read_bytes());v.report.write_text(json.dumps(p,indent=2));print(json.dumps(p,indent=2))
