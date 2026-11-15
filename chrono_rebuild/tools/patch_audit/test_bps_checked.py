import hashlib,tempfile,pathlib,struct,zlib,unittest
import bps_checked as b
class Test(unittest.TestCase):
 def test_all(self):
  with tempfile.TemporaryDirectory() as d:
   s=pathlib.Path(d)/'s';t=pathlib.Path(d)/'t';p=pathlib.Path(d)/'p'
   s.write_bytes(bytes(range(256))*500);t.write_bytes(s.read_bytes()[:70000]+b'changed'+s.read_bytes()[70007:]+b'end')
   m={'source_sha256':hashlib.sha256(s.read_bytes()).hexdigest(),'target_sha256':hashlib.sha256(t.read_bytes()).hexdigest()};sha=m['source_sha256']
   r=b.build(s,t,p,m,sha);self.assertTrue(r['streamed_roundtrip']);good=p.read_bytes()
   with self.assertRaises(FileExistsError):b.build(s,t,p,m,sha)
   self.assertEqual(p.read_bytes(),good)
   for offset in (0,8,len(good)//2,len(good)-12,len(good)-8,len(good)-4):
    bad=bytearray(good);bad[offset]^=1;p.write_bytes(bad)
    with self.assertRaises(b.Invalid):b.verify(s,p,m,sha)
   p.write_bytes(good);s.write_bytes(b'badrevision')
   with self.assertRaises(b.Invalid):b.verify(s,p,m,sha)
   s.write_bytes(bytes(range(256))*500);p.unlink()
   with self.assertRaises(b.Invalid):b.build(s,t,p,m,sha,literal_limit=0)
   self.assertFalse(p.exists())
   with self.assertRaises(b.Invalid):b.build(s,t,p,m)
   for n in [0,1,127,128,255,65535,2**32,2**63-1]:
    import io
    q=b.enc(n);self.assertEqual(b.dec(io.BytesIO(q),len(q)),n)

class Shifted(unittest.TestCase):
 def test_sector_shift_and_backwards_copy(self):
  with tempfile.TemporaryDirectory() as d:
   import random
   rng=random.Random(199)
   source=b''.join(rng.randbytes(2352) for _ in range(32))
   target=source[:2352*3]+b'newsector'.ljust(2352,b'!')+source[2352*3:]+source[:2352*2]
   s=pathlib.Path(d)/'s';t=pathlib.Path(d)/'t';p=pathlib.Path(d)/'p';s.write_bytes(source);t.write_bytes(target)
   m={'source_sha256':hashlib.sha256(source).hexdigest(),'target_sha256':hashlib.sha256(target).hexdigest()}
   report=b.build(s,t,p,m,m['source_sha256']);self.assertEqual(report['literal_bytes'],sum(x!=y for x,y in zip(target[2352*3:2352*4],source[2352*3:2352*4])))
   # Separate byte-array reference decoder with independently expressed BPS varint.
   patch=p.read_bytes();cursor=4
   def number():
    nonlocal cursor
    value=0;shift=0
    while True:
     octet=patch[cursor];cursor+=1;value+=(octet&127)<<shift
     if octet&128:return value
     shift+=7;value+=1<<shift
   self.assertEqual(number(),len(source));size=number();meta=number();cursor+=meta;result=bytearray();relative=0;negative=0
   while len(result)<size:
    command=number();length=(command>>2)+1;mode=command&3
    if mode==0:result.extend(source[len(result):len(result)+length])
    elif mode==1:result.extend(patch[cursor:cursor+length]);cursor+=length
    elif mode==2:
     q=number();delta=q//2
     if q&1:relative-=delta;negative+=1
     else:relative+=delta
     result.extend(source[relative:relative+length]);relative+=length
    else:self.fail('unexpected TargetCopy')
   self.assertEqual(bytes(result),target);self.assertGreater(negative,0);self.assertEqual(cursor,len(patch)-12)
 def test_shifted_payload_changed_headers(self):
  with tempfile.TemporaryDirectory() as d:
   import random
   rng=random.Random(229);sectors=[rng.randbytes(2352) for _ in range(20)]
   changed=[]
   for sector in sectors:
    q=bytearray(sector);q[12]^=1;changed.append(bytes(q))
   source=b''.join(sectors);target=b'X'*2352+b''.join(changed)
   s=pathlib.Path(d)/'s';t=pathlib.Path(d)/'t';p=pathlib.Path(d)/'p';s.write_bytes(source);t.write_bytes(target)
   m={'source_sha256':hashlib.sha256(source).hexdigest(),'target_sha256':hashlib.sha256(target).hexdigest()}
   result=b.build(s,t,p,m,m['source_sha256'])
   self.assertLessEqual(result['literal_bytes'],2352+20)
 def test_repaired_crc_malformed_commands(self):
  with tempfile.TemporaryDirectory() as d:
   s=pathlib.Path(d)/'s';p=pathlib.Path(d)/'p';source=b'abcdefgh';s.write_bytes(source)
   m={'source_sha256':hashlib.sha256(source).hexdigest(),'target_sha256':hashlib.sha256(b'a').hexdigest()};meta=b.json.dumps(m,sort_keys=True,separators=(',',':')).encode()
   head=b'BPS1'+b.enc(8)+b.enc(1)+b.enc(len(meta))+meta
   def malformed(command):
    data=head+command+struct.pack('<II',zlib.crc32(source),zlib.crc32(b'a'));p.write_bytes(data+struct.pack('<I',zlib.crc32(data)))
    with self.assertRaises(b.Invalid):b.verify(s,p,m,m['source_sha256'])
   malformed(b.enc(2)+b.enc(3)) # source copy negative offset -1
   malformed(b.enc(2)+b.enc(16)) # source copy beyond end
   malformed(b.enc(3)) # unsupported TargetCopy
   malformed(b.enc(4)) # command length exceeds target
   malformed(b.enc(1)) # missing literal
   malformed(b.enc(0)+b.enc(0)) # trailing command

if __name__=='__main__':unittest.main()
