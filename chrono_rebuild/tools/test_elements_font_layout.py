#!/usr/bin/env python3
"""Compile actual font_y function in isolation; no emulator/game execution."""
from pathlib import Path
import subprocess,tempfile
src=Path(__file__).with_name('party_hook.c').read_text()
start=src.index('static __attribute__((minsize)) int font_y(')
end=src.index('\nstatic unsigned glyph_code',start)
code='''#include <assert.h>\nstatic unsigned cc_status_view,test_allocate_modal;\n#define CC_ALLOCATE_MODAL test_allocate_modal\n'''+src[start:end]+'''
int main(void){
 cc_status_view=2;
 for(int c=0;c<3;c++){
  int source[]={40,56,74,90,106};
  for(int r=0;r<5;r++){
   int y=font_y(55,source[r]+132*c);
   assert(y==18+66*c+11*r);
   if(r)assert(y-font_y(55,source[r-1]+132*c)>=11);
  }
  assert(font_y(55,106+132*c)+10 < (154+132*c)/2);
  assert(font_y(55,40+132*c) > (27+132*c)/2);
 }
 assert(font_y(288,340)==168); /* right description untouched */
 assert(font_y(288,358)==179);
 cc_status_view=7;
 for(int ly=380;ly<=398;ly+=18){int adjusted=ly-18;assert(font_y(260,adjusted)==185+11*((ly-380)/18));assert(font_y(260,adjusted)+10<=206);}
 test_allocate_modal=4;for(int i=0;i<4;i++)assert(font_y(277,344+18*i)==169+10*i);test_allocate_modal=0;
 assert(font_y(260,344)==174);assert(font_y(260,362)==185);assert(font_y(260,380)==196);
 cc_status_view=3;assert(font_y(55,56)==24); /* Equip unchanged */
 return 0;
}
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'t.c';p.write_text(code);binary=Path(d)/'test'
 subprocess.run(['gcc','-O1','-fsanitize=address,undefined',str(p),'-o',str(binary)],check=True)
 import os
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0')
 subprocess.run([str(binary)],check=True,env=env)
print('Elements actual font_y: 3-card spacing/border bounds PASS')
