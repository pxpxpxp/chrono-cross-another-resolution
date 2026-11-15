from pathlib import Path
import struct,json
b=Path('/tmp/chrono_extracted/SLUS_010.41').read_bytes()[2048:]
u=lambda d,o:struct.unpack_from('<I',d,o)[0]
writer=b[0x3c34:0x3c58]
r={'putdispenv':'800127e0','vsync':'800278e4','resident_direct_putdispenv_callers':[],'literal_gp1_pointers':[],'writer_copies':[],'ram_observations':[]}
for o in range(0,len(b)-3,4):
 w=u(b,o)
 if w==0x0c000000|((0x800127e0>>2)&0x3ffffff):r['resident_direct_putdispenv_callers'].append(hex(o+0x80010000))
 if w==0x1f801814:r['literal_gp1_pointers'].append(hex(o+0x80010000))
 if b[o:o+36]==writer:r['writer_copies'].append(hex(o+0x80010000))
for p in sorted(Path('chrono_private').glob('module195*.ram')):
 d=p.read_bytes()
 if len(d)!=0x200000:continue
 copies=[];at=0
 while True:
  at=d.find(writer,at)
  if at<0:break
  if at%4==0:copies.append(hex(at+0x80000000))
  at+=1
 r['ram_observations'].append({'file':p.name,'unpatched_exact_writer_copies':copies,'dispatch_slot':hex(u(d,0x63da8)),'gp1_pointer':hex(u(d,0x63ee8)),'vsync_gpu_pointer':hex(u(d,0x69c00))})
r['limits']='Exact-pattern copies only, not semantically equivalent or compressed/unloaded code. Disc 2 input unavailable.'
Path(__file__).with_name('results.json').write_text(json.dumps(r,indent=2))
print(len(r['ram_observations']),r['literal_gp1_pointers'],r['writer_copies'])
