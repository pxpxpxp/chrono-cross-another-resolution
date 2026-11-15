#include <stdint.h>
typedef uint32_t U;
__attribute__((section(".rodata.font"))) static const uint16_t keys[]={0x23a,0x246,0x250,0x25b,0x266,0x371,0x27c,0x387,0x292,0x29d,0x2a7,0x2b4,0x2c1,0x2cf,0x2dc,0x2e8,0x2f3,0x1702,0x170f,0x1715,0x1721,0x172e,0x173a,0x1748,0x1751,0x175f,0x176b,0x1779,0x1786,0x1792,0x179f,0x17ab,0x17b7,0x17c7,0x17d3,0x17e0,0x17ec,0x17f7,0x2c01,0x2c0c,0x2c18,0x2c22,0x2c2b,0x2c37,0x2c43,0x2c48,0x2c51,0x2c5c,0x2c63,0x2c73,0x2c7e,0x2c8a,0x2c95,0x2ca1,0x2caa,0x2cb4,0x2cbd,0x2cc8,0x2cd3,0x2ce1,0x2ceb,0x2cf7};
__attribute__((noinline)) static unsigned code_for(U *p){
 unsigned op=p[1]>>24;if((*p>>24)<(op==0x64?4:9)||(op!=0x64&&op!=0x2c)||(p[3]>>16)!=0x2c3c)return 0;
 if((p[3]&65535)==0x410d)return 0x67; /* native exclamation */
 unsigned i;for(i=0;i<62;i++)if(keys[i]==(p[3]&65535))break;if(i==62)return 0;
 return i+40;
}
__attribute__((noinline)) static int run_x(U *p,U *cache,unsigned code){
 int x=(int16_t)p[2],delta=0;unsigned n=0;U *start=p;
 if(cache[0]==(uintptr_t)p&&cache[2]){
  int width=((p[1]>>24)==0x64?p[4]:p[4]-p[2])&65535;
  delta=(int)cache[1]-((unsigned char*)0x80072580)[code-32]+width+1;n=cache[2]-1;
 }else{
  int right=x;unsigned y=p[2]>>16;
  for(;n<96;n++){
   U tag=*p;if(tag&0x800000)break;unsigned addr=tag&0x1fffff;if(addr>0x1fffd8)break;
   p=(U*)(uintptr_t)(0x80000000u|addr);unsigned c=code_for(p);if(!c||(p[2]>>16)!=y)break;
   int left=(int16_t)p[2],width=((p[1]>>24)==0x64?p[4]:p[4]-p[2])&65535;
   int gap=right-left-width-1;if(gap<0||gap>8)break;
   delta+=((unsigned char*)0x80072580)[c-32]-width-1;right=left;
  }
 }
 cache[0]=0x80000000u|(*start&0x1fffff);cache[1]=delta;cache[2]=n;
 return x+delta;
}
__attribute__((noinline,section(".text.font"))) U *title_font(U *p,U *out,U *limit,U **last){
 unsigned code=code_for(p);if(!code)return 0;
 const uint16_t*g=(void*)(0x800567d0+(code-32)*22);
 int x=run_x(p,limit,code),y=(int16_t)(p[2]>>16)>>1;
 if(y==123)y=121;else if(y==134)y=132;else if(y==175)y=181;else if(y==184)y=195;
 unsigned rgb=((p[1]&0x7f7f7f)*2)|(((p[1]&0x808080)>>7)*255);
 for(int row=0;row<11;row++){unsigned bits=(unsigned)(g[row]&0xffe0)<<16;int c=0;while(bits){while(!(bits&0x80000000u)){bits<<=1;c++;}int start=c;do{bits<<=1;c++;}while(bits&0x80000000u);
  if(out+4>=limit)return (U*)1;
  if(*last)**last=(**last&0xff000000)|((uintptr_t)out&0xffffff);
  out[0]=0x03ffffff;out[1]=0x60000000|rgb;out[2]=(uint16_t)(x+start)|((U)(uint16_t)(y+row)<<16);out[3]=0x10000|(c-start);*last=out;out+=4;
 }}
 return out;
}
