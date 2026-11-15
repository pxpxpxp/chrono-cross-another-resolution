"""Build equivalent compact static labels; no game assets embedded."""
import re,ast,json
from pathlib import Path
p=Path('chrono_private/party102_unpacked.c');s=p.read_text();a=s.index('struct Label {');b=s.index('void cc_allocate_prepare',a);block=s[a:b];rows=[];pool=b''
for uv,size,page,string in re.findall(r'\{(0x[0-9a-f]+),(\d+),(\d+),("(?:\\.|[^"\\])*")\}',block):
 text=ast.literal_eval(string);page=int(page);assert page in (12,13);size=int(size);assert size<0x8000;off=len(pool);pool+=text.encode()+b'\0';rows.append((uv,size|((page-12)<<15),off,text))
assert len(rows)==40
new='struct Label {uint32_t uv;unsigned short size,offset;};\nstatic const char label_pool[]='+json.dumps(pool.decode()).replace('\\u0000','\\000')+';\nstatic const struct Label words[]={\n'+''.join('{%s,%d,%d}, /* %s */\n'%(u,z,o,t)for u,z,o,t in rows)+'};\n'
s=s[:a]+new+s[b:];s=s.replace('words[z].size==(width|(height<<8))&&words[z].page==(page&31)','(words[z].size&0x7fff)==(width|(height<<8))&&12+(words[z].size>>15)==(page&31)').replace('const char *label=words[z].s;','const char *label=label_pool+words[z].offset;')
Path('chrono_rebuild/tools/party102_candidate.c').write_text(s)
Path('chrono_rebuild/font_audit/static_label_pack102.json').write_text(json.dumps({'rows':rows,'pool_bytes':len(pool),'old_stride':12,'new_stride':8},indent=2))
