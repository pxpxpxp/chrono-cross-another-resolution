import random,unittest
from lzss import pack,unpack
class PayloadTests(unittest.TestCase):
 def test_roundtrips(self):
  rng=random.Random(640240)
  for b in [b'',b'a',b'\0'*16384,bytes(range(256))*30,bytes(rng.randrange(256)for _ in range(8192)),b'ABCABCABCABCD'*700]:
   self.assertEqual(unpack(pack(b),len(b)),b)
 def test_reject_bad_reference(self):
  with self.assertRaises(ValueError):unpack(b'\0\0\0',3)
if __name__=='__main__':unittest.main()
