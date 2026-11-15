"""Build metadata and validate custom ELF section; no game bytes."""
from pathlib import Path
import struct,sys
if '--extract'not in sys.argv:
 b=Path('/tmp/party_next.bin').read_bytes();assert 0<len(b)<0x3f00
 s=Path('chrono_rebuild/tools/party_boot.S').read_text().replace('HOOK_END',hex(0x2000+len(b)))
 Path('/tmp/party_next.S').write_text(s)
else:
 b=Path('/tmp/party_next.elf').read_bytes();assert b[:5]==b'\x7fELF\x01'
 off=struct.unpack_from('<I',b,32)[0];esz,n,idx=struct.unpack_from('<HHH',b,46)
 hs=[struct.unpack_from('<10I',b,off+i*esz)for i in range(n)];h=hs[idx];names=b[h[4]:h[4]+h[5]]
 boot=None
 for h in hs:
  if names[h[0]:].split(b'\0')[0]==b'.text':assert h[3]==0x801f4c10;boot=b[h[4]:h[4]+h[5]]
 assert boot is not None and 500<len(boot)<=648
 blob=boot.ljust(648,b'\0')+Path('/tmp/party_next.lzss').read_bytes();blob+=b'\0'*(-len(blob)%8)
 assert len(blob)<5024,'Payload exceeds verified adjacent free space'
 Path('/tmp/party_next_payload.bin').write_bytes(blob);print('payload',len(blob))
