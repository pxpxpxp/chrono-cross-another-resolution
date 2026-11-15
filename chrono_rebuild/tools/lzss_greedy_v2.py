"""Small 4KiB-window research payload compressor; original tooling."""
def pack(src):
 out=bytearray();p=0
 while p<len(src):
  f=len(out);out.append(0)
  for bit in range(8):
   if p>=len(src):break
   best=0;off=0
   for q in range(max(0,p-4096),p):
    n=0
    while n<273 and p+n<len(src) and src[q+n]==src[p+n]:n+=1
    if n>best:best=n;off=p-q
   if best>=3:
    v=((min(best,18)-3)<<12)|(off-1);out+=v.to_bytes(2,'little')
    if best>=18:out.append(best-18)
    p+=best
   else:out[f]|=1<<bit;out.append(src[p]);p+=1
 return bytes(out)
def unpack(src,size):
 out=bytearray();p=0
 while len(out)<size:
  flags=src[p];p+=1
  for bit in range(8):
   if len(out)>=size:break
   if flags>>bit&1:out.append(src[p]);p+=1
   else:
    v=int.from_bytes(src[p:p+2],'little');p+=2;off=(v&4095)+1
    if off>len(out):raise ValueError('invalid backreference')
    n=(v>>12)+3
    if n==18:n+=src[p];p+=1
    for _ in range(n):out.append(out[-off])
 if len(out)!=size:raise ValueError('size mismatch')
 return bytes(out)
if __name__=='__main__':
 import sys
 from pathlib import Path
 b=Path(sys.argv[1]).read_bytes();z=pack(b);assert unpack(z,len(b))==b
 Path(sys.argv[2]).write_bytes(z);print(len(b),len(z))
