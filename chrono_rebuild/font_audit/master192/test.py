from pathlib import Path
import ctypes,re,json,struct
from functools import reduce
r=Path('chrono_private/module186_postshop_status.ram').read_bytes();codes=[int(x)for x in re.search(r'map\[\]=\{([^}]+)',Path('chrono_rebuild/font_audit/master192/renderer.h').read_text()).group(1).split(',')]
font=(ctypes.c_uint16*(120*11)).from_buffer_copy(r[0x567d0:0x567d0+120*22]);adv=(ctypes.c_ubyte*120).from_buffer_copy(r[0x72580:0x72580+120]);lib=ctypes.CDLL(str(Path('chrono_private/master192.so').resolve()));lib.render.argtypes=[ctypes.POINTER(ctypes.c_uint16),ctypes.POINTER(ctypes.c_ubyte),ctypes.c_char_p,ctypes.c_uint,ctypes.POINTER(ctypes.c_uint32),ctypes.c_uint]
hints=json.loads(Path('chrono_rebuild/font_audit/menu170/master7_row_hints.json').read_text());glyphs={};maxwords=0
for ch,groups in hints.items():
 code=codes[ord(ch)-32];g=list(font[(code-32)*11:(code-31)*11]);merge=4 if ch=='%' else 3 if ch=='S' else 1;rows=g[:merge]+[g[merge]|g[merge+1]]+g[merge+2:];expected=set()
 for y,b in enumerate(rows):
  x=0
  while x<11:
   if not b&(0x8000>>x):x+=1;continue
   a=x
   while x<11 and b&(0x8000>>x):x+=1
   left=a*8//5;right=left+((x-a)*8+2)//5;expected|={(xx,y)for xx in range(left,right)}
 out=(ctypes.c_uint32*1028)();out[1024]=0xdeadbeef;n=lib.render(font,adv,ch.encode(),14,out,1024);assert n%4==0 and out[1024]==0xdeadbeef;actual=set()
 for i in range(0,n,4):
  assert out[i+1]==0x60ffffff;x=out[i+2]&65535;y=out[i+2]>>16;w=out[i+3]&65535;h=out[i+3]>>16;actual|={(xx,yy)for xx in range(x,x+w)for yy in range(y,y+h)}
 assert actual==expected,ch;glyphs[ch]=actual;maxwords=max(maxwords,n)
over=[]
for a,p in glyphs.items():
 advance=(adv[codes[ord(a)-32]-32]*8+2)//5
 for b,q in glyphs.items():
  if p&{(x+advance,y)for x,y in q}:over.append(a+b)
assert not over
result={'glyphs':len(glyphs),'pairs':len(glyphs)**2,'independent_expected_hint_raster_match':True,'opcode':'0x60','canaries':True,'overlap_pairs':over,'max_words_per_glyph':maxwords,'scope':'Source-only role14, private actual RAM font input, not game runtime or optical parity'}
Path('chrono_rebuild/font_audit/master192/results.json').write_text(json.dumps(result,indent=2));print(result)
