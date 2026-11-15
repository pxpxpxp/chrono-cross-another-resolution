"""Compare read-only owned ELF sections to actual runtime RAM; emit hashes only."""
from pathlib import Path
import argparse,struct,hashlib,json
p=argparse.ArgumentParser();p.add_argument('elf',type=Path);p.add_argument('ram',type=Path);a=p.parse_args();e=a.elf.read_bytes();r=a.ram.read_bytes();assert len(r)==0x200000
shoff=struct.unpack_from('<I',e,32)[0];esz,n,ix=struct.unpack_from('<HHH',e,46);h=[struct.unpack_from('<10I',e,shoff+i*esz)for i in range(n)];s=h[ix];names=e[s[4]:s[4]+s[5]];report={}
for s in h:
 name=names[s[0]:].split(b'\0')[0].decode()
 if name not in ['.entry','.text','.rodata']:continue
 addr,off,size=s[3:6];assert 0x80000000<=addr and addr+size<=0x80200000
 expected=e[off:off+size];actual=r[addr&0x1fffff:(addr&0x1fffff)+size];assert expected==actual,(name,'loaded code identity differs')
 report[name]={'address':hex(addr),'bytes':size,'sha256':hashlib.sha256(actual).hexdigest()}
assert report;print(json.dumps(report,indent=2))
