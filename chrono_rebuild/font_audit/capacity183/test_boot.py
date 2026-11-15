"""Own-code MIPS subset test: synthetic RAM/heap, stubbed external APIs. NOT PSX runtime."""
from pathlib import Path
import struct,json,hashlib
BASE=Path('chrono_private/integration183'); REPORT=json.loads(Path('chrono_rebuild/font_audit/integration183/build_report.json').read_text())
BOOT=(BASE/'boot.bin').read_bytes(); MAIN=(BASE/'main.bin').read_bytes(); HELP=Path('chrono_private/helper183/helper.bin').read_bytes()
assert hashlib.sha256(BOOT).hexdigest()==REPORT['boot_sha256']
assert hashlib.sha256(MAIN).hexdigest()==REPORT['main_sha256']
assert hashlib.sha256(HELP).hexdigest()==REPORT['helper']['sha256']
U=0xffffffff
def signed(x):return x if x<0x80000000 else x-0x100000000
class Machine:
 def __init__(self,case):
  self.case=case;self.mem={};self.r=[0]*32;self.lo=0;self.pc=0x801f4c10;self.npc=self.pc+4;self.pending=None;self.calls=[];self.alloc=[];self.freed=[];self.steps=0;self.waits=0;self.zero_checked=False
  self.put(self.pc,BOOT);self.r[29]=0x801ff000;self.r[31]=0xdead0000;self.r[4]=0x801f1234;self.r[28]=0x80076540
  # Native linked-list encoding: predecessor address bits2..22 in low21, status bits21..23.
  self.w32(0x8007ee48,0x801feff8);self.w32(0x801feff8,0);self.w32(0x801feffc,((0x80170000&0x7fffff)>>2)|(1<<21))
  self.w32(0x80170000,0x80198208 if case!='insufficient' else 0x80198204);self.w32(0x80170004,0)
  self.w32(0x80087878,5)
 def put(self,a,b):
  for i,v in enumerate(b):self.mem[(a+i)&U]=v
 def u32(self,a):return sum(self.mem.get((a+i)&U,0)<<(8*i) for i in range(4))
 def w32(self,a,v):self.put(a,struct.pack('<I',v&U))
 def api(self,p):
  # External stub models a native prologue consuming a pending delay-slot load.
  # Native implementation/load-delay safety is outside this synthetic model.
  if self.pending:
   reg,value=self.pending
   if reg:self.r[reg]=value
   self.pending=None
  a=self.r[4:8];self.calls.append((hex(p),a[:2]));v=0
  if p==0x8003d070:
   idx=len([c for c in self.calls if c[0]==hex(p)])
   if self.case==f'alloc{idx}_fail':v=0
   else:
    v=a[1];self.alloc.append((v,a[0]));self.put(v,bytes([0xa5])*a[0])
  elif p==0x8003d504:self.freed.append(a[0])
  elif p==0x8004582c:self.w32(0x80087878,a[0])
  elif p==0x80044924:v=16128 if a[0]==6023 else len(HELP)+(8 if self.case=='helper_length' else 0)
  elif p==0x80044ee0:
   self.waits+=1
   v=1 if (self.case=='pre_io_busy' and self.waits==1) or(self.case=='post_io_error' and self.waits==2) else 0
  elif p==0x80046698:
   assert all(self.mem.get(x,0)==0 for x in range(0x8018e208,0x80198208)), 'helper allocation not wholly zeroed'
   assert self.u32(a[0])==6023 and self.u32(a[0]+4)==0x8018a200 and self.u32(a[0]+8)==6025 and self.u32(a[0]+12)==0x8018e208 and self.u32(a[0]+16)==0
   self.zero_checked=True;self.put(0x8018a200,MAIN);self.put(0x8018e208,HELP)
   if self.case=='helper_hash':self.mem[0x8018e228]^=1
   if self.case=='helper_header':self.mem[0x8018e208]^=1
   if self.case=='main_hash':self.mem[0x8018a208]^=1
   v=U if self.case=='request_error' else 0
  elif p not in (0x80011fb0,0xa0,0x800000a0,0x801d9430):raise AssertionError(('unknown external',hex(p)))
  self.r[2]=v;self.pc=self.r[31];self.npc=self.pc+4
 def run(self):
  external={0x8003d070,0x8003d504,0x8004582c,0x80044924,0x80044ee0,0x80046698,0x80011fb0,0xa0,0x800000a0,0x801d9430}
  while self.steps<500000:
   if self.pc in (0x800125a4,0x8018a200):break
   if self.pc in external:self.api(self.pc);continue
   # Execute only own boot or checksum-verified own main installer.
   assert 0x801f4c10<=self.pc<0x801f5320 or int(REPORT['installer'],16)<=self.pc<0x8018e100,hex(self.pc)
   self.steps+=1;pc=self.pc;w=self.u32(pc);op=w>>26;s=(w>>21)&31;t=(w>>16)&31;d=(w>>11)&31;sa=(w>>6)&31;fn=w&63;imm=w&65535;si=imm if imm<32768 else imm-65536
   a,b=self.r[s],self.r[t];writes={};load=None;target=None
   if op==0:
    if fn==0:writes[d]=b<<sa
    elif fn==2:writes[d]=b>>sa
    elif fn==33:writes[d]=a+b
    elif fn==35:writes[d]=a-b
    elif fn==37:writes[d]=a|b
    elif fn==38:writes[d]=a^b
    elif fn==43:writes[d]=int(a<b)
    elif fn==8:target=a
    elif fn==25:self.lo=(a*b)&U
    elif fn==18:writes[d]=self.lo
    else:raise AssertionError((hex(pc),hex(w),'special'))
   elif op in (2,3):
    target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
    if op==3:writes[31]=pc+8
   elif op in (4,5,1):
    taken=(a==b) if op==4 else(a!=b) if op==5 else signed(a)<0
    assert op!=1 or t==0
    if taken:target=pc+4+4*si
   elif op==9:writes[t]=a+si
   elif op==12:writes[t]=a&imm
   elif op==13:writes[t]=a|imm
   elif op==15:writes[t]=imm<<16
   elif op==35:load=(t,self.u32((a+si)&U))
   elif op==36:load=(t,self.mem.get((a+si)&U,0))
   elif op==43:self.w32((a+si)&U,b)
   else:raise AssertionError((hex(pc),hex(w),'opcode'))
   if self.pending:
    reg,value=self.pending
    if reg not in writes and reg:self.r[reg]=value
   for reg,value in writes.items():
    if reg:self.r[reg]=value&U
   self.pending=load;self.pc=self.npc;self.npc=(target if target is not None else self.npc+4)&U;self.r[0]=0
  else:raise AssertionError('step limit')
  assert self.r[29]==0x801ff000 and self.r[28]==0x80076540 and self.r[4]==0x801f1234,'ABI restoration'
  return dict(case=self.case,steps=self.steps,exit=hex(self.pc),sentinel=hex(self.u32(0x801f5310)),allocations=[list(q)for q in self.alloc],frees=self.freed,group=self.u32(0x80087878),whole_helper_zero_verified=self.zero_checked)
results=[]
for case in ['success','insufficient','alloc1_fail','alloc2_fail','helper_length','helper_header','helper_hash','main_hash','request_error','post_io_error','pre_io_busy']:
 m=Machine(case);r=m.run();expected=[]
 if case=='alloc2_fail':expected=[0x8018a200]
 if case in ['helper_length','helper_header','helper_hash','main_hash']:expected=[0x8018e208,0x8018a200]
 if case=='success':assert m.alloc==[(0x8018a200,0x4000),(0x8018e208,0xa000)]
 assert m.freed==expected,(case,m.freed,expected)
 assert r['exit']==('0x8018a200'if case=='success'else'0x800125a4')
 assert r['sentinel']==('0x8018a200'if case=='success'else'0x1')
 assert r['group']==5,(case,r)
 results.append(r)
print(json.dumps({'status':'synthetic own-code subset simulation, NOT game/runtime validation','boot_sha256':REPORT['boot_sha256'],'main_sha256':REPORT['main_sha256'],'cases':results},indent=2))
