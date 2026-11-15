"""Independent read-only actual BPS reference decode. Never writes target disc."""
import sys,mmap,hashlib,zlib,struct,json
source,patch=sys.argv[1:3]
expected_source,expected_target=sys.argv[3:5]
p=open(patch,'rb').read();assert p[:4]==b'BPS1'
sc,tc,pc=struct.unpack('<III',p[-12:]);assert zlib.crc32(p[:-4])==pc
at=4;end=len(p)-12
# Independent BPS biased little-endian base128 decoder.
def number():
 global at
 digits=[]
 for _ in range(10):
  assert at<end
  byte=p[at];at+=1;digits.append(byte&127)
  if byte>=128:break
 else:raise AssertionError('varint too long')
 answer=digits[-1]
 for digit in reversed(digits[:-1]):answer=(answer+1)*128+digit
 return answer
source_size=number();target_size=number();metadata_size=number();assert metadata_size<=end-at
metadata=p[at:at+metadata_size];at+=metadata_size
source_hash=hashlib.sha256();target_hash=hashlib.sha256();source_crc=0;target_crc=0;produced=0;copy_cursor=0;counts=[0,0,0,0];bytes_by_mode=[0,0,0,0]
with open(source,'rb') as sf,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as src:
 assert len(src)==source_size
 for start in range(0,len(src),1048576):
  chunk=src[start:start+1048576];source_hash.update(chunk);source_crc=zlib.crc32(chunk,source_crc)
 assert source_crc==sc and source_hash.hexdigest()==expected_source
 while produced<target_size:
  command=number();kind=command%4;length=command//4+1;assert produced+length<=target_size
  counts[kind]+=1;bytes_by_mode[kind]+=length
  if kind==0:offset=produced;assert offset+length<=len(src)
  elif kind==1:offset=at;assert at+length<=end;at+=length
  elif kind==2:
   signed=number();magnitude=signed//2;copy_cursor=copy_cursor-magnitude if signed%2 else copy_cursor+magnitude;offset=copy_cursor;assert 0<=offset<=len(src)-length;copy_cursor+=length
  else:raise AssertionError('unexpected TargetCopy in frozen producer output')
  for start in range(0,length,1048576):
   n=min(1048576,length-start);chunk=p[offset+start:offset+start+n] if kind==1 else src[offset+start:offset+start+n];assert len(chunk)==n;target_hash.update(chunk);target_crc=zlib.crc32(chunk,target_crc)
  produced+=length
 assert at==end and target_crc==tc and target_hash.hexdigest()==expected_target
result={'independent_reference_decode':True,'source_sha256':source_hash.hexdigest(),'target_sha256':target_hash.hexdigest(),'patch_sha256':hashlib.sha256(p).hexdigest(),'source_crc32':f'{source_crc:08x}','target_crc32':f'{target_crc:08x}','patch_crc32':f'{pc:08x}','source_bytes':source_size,'target_bytes':target_size,'patch_bytes':len(p),'command_counts':counts,'bytes_by_mode':bytes_by_mode,'target_disc_written':False,'limitations':'Reference covers emitted SourceRead/TargetRead/SourceCopy; rejects TargetCopy. This validates patch format/content, not hardware behavior or release approval.'}
print(json.dumps(result,indent=2))
