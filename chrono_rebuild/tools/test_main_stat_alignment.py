#!/usr/bin/env python3
from pathlib import Path
import tempfile,subprocess,os
import sys
s=Path(sys.argv[1]).read_text() if len(sys.argv)>1 else Path(__file__).with_name('party_hook.c').read_text();a=s.index('    /* BEGIN bounded Main center-stat');b=s.index('    /* END bounded Main center-stat',a)
fn='''#include <assert.h>\n#include <stdint.h>\nstatic int shift(unsigned mode,unsigned ch,unsigned uv,unsigned page,unsigned width,unsigned height,unsigned op,unsigned n,int sx,int sy){uint32_t head[4]={0,0,(uint16_t)sx|((uint32_t)(uint16_t)sy<<16),uv};int stat_dx=0;\n'''+s[a:b]+'''\nreturn stat_dx;}\n'''
fn+='''int main(void){
 for(int c=0;c<3;c++)for(int r=0;r<2;r++){
 int y=89+84*c+16*r;
 assert(shift(0,'8',0x34f61448,0x106d,8,10,0x2c,9,346+16*c,y)==-4);
 assert(shift(0,'1',0x34f6140e,0x6d,6,10,0x64,4,355+16*c,y)==-5);
 assert(shift(1,'8',0x34f61448,0x6d,8,10,0x64,4,346+16*c,y)==0);
 assert(shift(0,'8',0x34f61448,0x6c,8,10,0x64,4,346+16*c,y)==0);
 assert(shift(0,'8',0x34f61448,0x6d,7,10,0x64,4,346+16*c,y)==0);
 assert(shift(0,'8',0x34f61448,0x6d,8,10,0x64,4,298+16*c,y)==0);
 assert(shift(0,'8',0x34f61448,0x6d,8,10,0x64,4,410+16*c,y)==0);
 }
 assert(shift(0,'8',0x34f61448,0x6d,8,10,0x64,4,346,90)==0);
 assert(shift(0,'8',0x34f601c1,0x6d,8,10,0x64,4,346,89)==0);
 return 0;}
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'t.c';p.write_text(fn);binary=Path(d)/'t';subprocess.run(['gcc','-O1','-fsanitize=address,undefined',str(p),'-o',str(binary)],check=True);subprocess.run([str(binary)],check=True,env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0'))
print('Actual Main bounded center-stat branch PASS')
