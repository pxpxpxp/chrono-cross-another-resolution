import struct,random,json,hashlib
from pathlib import Path
BASE=0x80000000
original=Path('/tmp/chrono_extracted/SLUS_010.41').read_bytes()
elf=Path('chrono_rebuild/font_audit/resident_guard195/study.elf').read_bytes()
shoff=struct.unpack_from('<I',elf,32)[0];shent,shnum,shstr=struct.unpack_from('<HHH',elf,46)
sections=[struct.unpack_from('<10I',elf,shoff+i*shent)for i in range(shnum)];strings=sections[shstr];names=elf[strings[4]:strings[4]+strings[5]]
text=next(s for s in sections if names[s[0]:].split(b'\0',1)[0]==b'.text');code=elf[text[4]:text[4]+text[5]];assert text[3]==0x80010008 and len(code)==172

def signed(x,bits=32):return x-(1<<bits) if x&(1<<(bits-1)) else x

def run(compact,seed,stack,reserved,guard_command=None):
 rng=random.Random(seed);r=[rng.getrandbits(32)for _ in range(32)];r[0]=0;r[31]=0x80005550
 mem=bytearray(2097152);mem[0x10000:0x10000+len(original)-2048]=original[2048:]
 if compact:mem[0x10008:0x100b4]=code
 struct.pack_into('<I',mem,0x100b8,stack);struct.pack_into('<I',mem,0x6ad88,reserved)
 mem[0x6ce24:0x8e490]=b'\xa5'*(0x8e490-0x6ce24)
 # Reserved size lies outside BSS. Adjacent data canaries remain intact.
 pc=0x80010008;branch=None;load=None;stores=[];calls=[];gpu=[]
 if guard_command is not None:
  pc=0x80010084 if compact else 0x80013c34;r[4]=guard_command;struct.pack_into('<I',mem,0x63ee8,0x1f801814)
 def read(a):
  assert BASE<=a<=BASE+len(mem)-4 and not a&3,hex(a)
  return struct.unpack_from('<I',mem,a-BASE)[0]
 def write(a,v,width=4):
  if a==0x1f801814:gpu.append(v);return
  assert BASE<=a<=BASE+len(mem)-width,hex(a)
  if width==4:assert not a&3;struct.pack_into('<I',mem,a-BASE,v)
  else:mem[a-BASE]=v&255
  stores.append((a,v,width))
 for step in range(400000):
  if pc==0x80005550:return {'r':r,'gpu':gpu,'stores':stores,'memory':mem}
  if pc==0x800228d4:
   calls.append(tuple(r));ret=r[31]
   for k in [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25]:r[k]=(k*0x1020304+0x87654321)&0xffffffff
   pc=ret;continue
  if pc==0x8001a6b0:return {'r':r,'calls':calls,'memory':mem,'stores':stores,'steps':step}
  word=read(pc);op=word>>26;rs=word>>21&31;rt=word>>16&31;rd=word>>11&31;sa=word>>6&31;fn=word&63;imm=word&65535;oldload=load;oldbranch=branch;load=None;branch=None;written=set()
  def setreg(k,v):
   if k:r[k]=v&0xffffffff;written.add(k)
  if word==0:pass
  elif op==15:setreg(rt,imm<<16)
  elif op in(8,9):
   value=signed(r[rs])+signed(imm,16)
   if op==8:assert -(1<<31)<=value<(1<<31),'signed ADDI overflow'
   setreg(rt,value)
  elif op==35:load=(rt,read((r[rs]+signed(imm,16))&0xffffffff))
  elif op==43:write((r[rs]+signed(imm,16))&0xffffffff,r[rt])
  elif op==40:write((r[rs]+signed(imm,16))&0xffffffff,r[rt],1)
  elif op in(4,5):
   if (r[rs]==r[rt])==(op==4):branch=(pc+4+signed(imm,16)*4)&0xffffffff
  elif op==3:setreg(31,pc+8);branch=((pc+4)&0xf0000000)|((word&0x3ffffff)<<2)
  elif op==0:
   if fn==0:setreg(rd,r[rt]<<sa)
   elif fn==2:setreg(rd,r[rt]>>sa)
   elif fn==8:branch=r[rs]
   elif fn==33:setreg(rd,r[rs]+r[rt])
   elif fn==35:setreg(rd,r[rs]-r[rt])
   elif fn==36:setreg(rd,r[rs]&r[rt])
   elif fn==37:setreg(rd,r[rs]|r[rt])
   elif fn==43:setreg(rd,int(r[rs]<r[rt]))
   else:raise AssertionError((hex(pc),hex(word)))
  else:raise AssertionError((hex(pc),hex(word)))
  if oldload and oldload[0]not in written:setreg(*oldload)
  pc=oldbranch if oldbranch is not None else pc+4
 raise AssertionError('step limit')

results=[]
for seed,stack,reserved in [(1,0x200000,0x8000),(2,0,0),(3,0xffffffff,0xffffffff),(4,0x7fffffff,0x80000000),(5,0x80000000,0x7fffffff),(6,0x200000,0x10000)]:
 a=run(False,seed,stack,reserved);b=run(True,seed,stack,reserved)
 assert a['memory'][:0x10008]==b['memory'][:0x10008] and a['memory'][0x100b4:]==b['memory'][0x100b4:];assert a['stores']==b['stores']
 assert len(a['calls'])==len(b['calls'])==1
 assert all(a['calls'][0][i]==b['calls'][0][i]for i in range(32)if i!=31)
 assert all(a['r'][i]==b['r'][i]for i in range(32)if i!=31)
 # Native main return goes to BREAK in both versions.
 for state in(a,b):assert struct.unpack_from('<I',state['memory'],state['r'][31]-BASE)[0]==0x0000004d
 results.append({'seed':seed,'stack':stack,'reserved':reserved,'original_steps':a['steps'],'compact_steps':b['steps'],'identical_memory_and_call_registers_except_return_addresses':True})
for command in range(256):
 for low in [0,4,32,36,0xff,0x123456,0xffffff]:
  v=command<<24|low;state=run(True,1,0x200000,0x8000,v);want=v&~0x24 if command==8 else v
  assert state['gpu']==[want] and state['memory'][0x6ceb8+command]==want&255 and state['r'][2]==command
  assert len(state['stores'])==1 and state['stores'][0][0]==0x8006ceb8+command
  native=run(False,1,0x200000,0x8000,v);assert native['gpu']==[v]
  assert all(state['r'][i]==native['r'][i]for i in range(32)if i not in(3,4))
report={'startup_cases':results,'guard_instruction_cases':1792,'extent_bytes':len(code),'guard_address':'80010084','source_exe_sha256':hashlib.sha256(original).hexdigest(),'scope':'Own MIPS subset instruction execution incl branch/load delay and stubbed BIOS InitHeap. No game runtime/ownership approval.'}
Path('chrono_rebuild/font_audit/resident_guard195/semantic_results.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
