"""Small 4KiB-window research payload compressor; original tooling."""
def pack(src):
 from collections import defaultdict,deque
 n=len(src);matches=[];hist=defaultdict(deque)
 for p in range(n):
  key=src[p:p+3];q=hist[key]
  while q and q[0]<p-4096:q.popleft()
  best=0;off=0
  for z in reversed(q):
   k=0
   while k<273 and p+k<n and src[z+k]==src[p+k]:k+=1
   if k>best:best=k;off=p-z
   if best==min(273,n-p):break
  matches.append((best,off));q.append(p)
 costs=[[0]*8 for _ in range(n+1)];choices=[[0]*8 for _ in range(n)]
 for p in range(n-1,-1,-1):
  mx,_=matches[p]
  for bit in range(8):
   nb=(bit+1)&7;best=1+costs[p+1][nb];take=1
   for k in range(3,mx+1):
    c=(2 if k<18 else 3)+costs[p+k][nb]
    if c<best:best=c;take=k
   costs[p][bit]=best+(bit==0);choices[p][bit]=take
 out=bytearray();p=0
 while p<n:
  f=len(out);out.append(0)
  for bit in range(8):
   if p>=n:break
   k=choices[p][bit]
   if k==1:out[f]|=1<<bit;out.append(src[p])
   else:
    off=matches[p][1];v=((min(k,18)-3)<<12)|(off-1);out+=v.to_bytes(2,'little')
    if k>=18:out.append(k-18)
   p+=k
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
