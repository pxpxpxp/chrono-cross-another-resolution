"""Independent tiny hand-built format tests, no production maker imported."""
import hashlib,struct,zlib,subprocess,tempfile
from pathlib import Path
ref=Path(__file__).with_name('reference_verify.py').resolve()
def var(n):
 out=bytearray()
 while n>=128:out.append(n&127);n=(n>>7)-1
 out.append(n|128);return bytes(out)
def patch(src,target,commands):
 p=b'BPS1'+var(len(src))+var(len(target))+var(0)+commands
 p+=struct.pack('<II',zlib.crc32(src),zlib.crc32(target));return p+struct.pack('<I',zlib.crc32(p))
with tempfile.TemporaryDirectory() as d:
 d=Path(d);src=b'abcdefghij';target=b'abcXYhij';s=d/'s';p=d/'p';s.write_bytes(src)
 good=patch(src,target,var((3-1)*4)+var((2-1)*4+1)+b'XY'+var((3-1)*4+2)+var(7*2))
 def run(data,sh=None,th=None):
  p.write_bytes(data);return subprocess.run(['python',str(ref),str(s),str(p),sh or hashlib.sha256(src).hexdigest(),th or hashlib.sha256(target).hexdigest()],capture_output=True).returncode
 assert run(good)==0
 assert run(good,sh='0'*64)!=0
 assert run(good,th='0'*64)!=0
 assert run(good[:-1])!=0
 bad=bytearray(good);bad[8]^=1;assert run(bad)!=0
 assert run(patch(src,target,var((20-1)*4)))!=0
 assert run(patch(src,target,var((8-1)*4+2)+var(20*2)))!=0
 assert run(patch(src,target,var((8-1)*4+3)+var(0)))!=0
 # Extra command after complete output must fail even with valid CRC.
 assert run(patch(src,target,var((8-1)*4+1)+target+var(0)))!=0
print('PASS reference synthetic SourceRead/TargetRead/SourceCopy; wrong hashes, CRC, truncation, bounds, TargetCopy and trailing command reject')
