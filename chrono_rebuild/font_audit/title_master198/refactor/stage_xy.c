/* Private native-font title stage. Owned overlay extension; parity incomplete. */
#include <stdint.h>
typedef uint32_t U;
extern U *title_font(U*,U*,U*,U**);
__attribute__((section(".data.font"))) static U *scratch;__attribute__((section(".data.font"))) static unsigned failed;
static unsigned edge(unsigned start,unsigned extent){unsigned end=start+extent;return end==256?255:(end&255);}
__attribute__((noinline,minsize)) static U xy(U p){return (p&65535)|((U)(uint16_t)((int16_t)(p>>16)>>1)<<16);}
static int acquire(void){if(failed)return 0;if(scratch)return 1;scratch=((void*(*)(unsigned,unsigned,unsigned))0x8003d8f4)(0xc000,1,2);if(!scratch){failed=1;return 0;}return 1;}
__attribute__((used)) void *title_disp(void *p){if(!acquire())return ((void*(*)(void*))0x800127e0)(p);((void(*)(int))0x80011fb0)(0);U*q=scratch+0x2ffb;for(int i=0;i<5;i++)q[i]=((U*)p)[i];((uint16_t*)q)[3]=224;((uint8_t*)q)[16]=0;((void*(*)(void*))0x800127e0)(q);return p;}
__attribute__((used)) void *title_env(void *p){if(!scratch||failed)return ((void*(*)(void*))0x80012614)(p);U *q=scratch+0x2fe4;for(int i=0;i<23;i++)q[i]=((U*)p)[i];int16_t*v=(int16_t*)q;v[1]>>=1;v[3]>>=1;v[5]>>=1;((void*(*)(void*))0x80012614)(q);return p;}
__attribute__((used)) void title_draw(U *src){
 if(!scratch||failed){((void(*)(U*))0x800125a4)(src);return;}
 ((void(*)(int))0x80011fb0)(0);
 U *o=scratch,*first=o,*last=0,*p=src;unsigned page=0;first[0x2fe0]=0;
 for(unsigned nodes=0;nodes<4096;nodes++){
  if((uintptr_t)p<0x80000000||(uintptr_t)p>0x801ffbfc)break;
  U tag=*p;unsigned n=tag>>24,op=p[1]>>24;U *in=p+1,*out=o+1;unsigned k=n;
  if(o+n+16>first+0x2fe0)break;
  if(n>=4){U*q=title_font(p,o,first+0x2fe0,&last);if(q==(U*)1)break;if(q){o=q;goto next;}}
  for(unsigned i=0;i<n;i++)out[i]=in[i];
  if(n){
   if(op>=0x20&&op<0x40){unsigned stride=1+!!(op&4)+!!(op&16),v=(op&8)?4:3;for(unsigned i=0;i<v;i++)out[1+i*stride]=xy(in[1+i*stride]);if(op&4)page=in[(op&16)?5:4]>>16;}
   else if(op>=0x40&&op<0x60){for(unsigned i=1;i<n;i+=1+!!(op&16)){if((op&8)&&(in[i]&0xf000f000)==0x50005000)break;out[i]=xy(in[i]);}}
   else if(op>=0x60&&op<0x80){if(op&24)break;int tex=op&4,w,h,x=(int16_t)in[1],y=(int16_t)(in[1]>>16);w=in[tex?3:2]&65535;h=in[tex?3:2]>>16;int y0=y>>1,y1=(y+h)>>1;
    if(tex){int u=in[2]&255,v=(in[2]>>8)&255;out[0]=(in[0]&0xffffff)|((0x2c|(op&3))<<24);out[1]=(uint16_t)x|((U)(uint16_t)y0<<16);out[2]=in[2];out[3]=(uint16_t)(x+w)|((U)(uint16_t)y0<<16);out[4]=edge(u,w)|(v<<8)|((page&511)<<16);out[5]=(uint16_t)x|((U)(uint16_t)y1<<16);out[6]=u|(edge(v,h)<<8);out[7]=(uint16_t)(x+w)|((U)(uint16_t)y1<<16);out[8]=edge(u,w)|(edge(v,h)<<8);k=9;}
    else{out[0]=(in[0]&0xffffff)|((0x60|(op&3))<<24);out[1]=xy(in[1]);out[2]=w|((y1-y0)<<16);k=3;}}
   else if(op==0xe1)page=in[0]&511;
   else if(op==0xe3||op==0xe4)out[0]=(in[0]&~(511u<<10))|((((in[0]>>10)&511)>>1)<<10);
   else if(op==0xe5){int y=(int)(in[0]<<10)>>21;out[0]=(in[0]&~(2047u<<11))|(((y>>1)&2047)<<11);}
  }
  *o=(k<<24)|0xffffff;if(last)*last=(*last&0xff000000)|((uintptr_t)o&0xffffff);last=o;o+=k+1;
  next:
  if(tag&0x800000){((void(*)(U*))0x800125a4)(first);return;}p=(U*)(0x80000000|(tag&0x1fffff));
 }
 failed=1; /* Fail closed rather than submit a truncated DMA list. */
}
__attribute__((noinline,used)) static void release(void){((void(*)(int))0x80011fb0)(0);if(scratch)((void(*)(void*))0x8003d504)(scratch);scratch=0;failed=0;}
__attribute__((used)) unsigned title_rebuild(unsigned a,unsigned b,unsigned c,unsigned d){release();return ((unsigned(*)(unsigned,unsigned,unsigned,unsigned))0x801d4330)(a,b,c,d);}
/* Shared MIPS trampoline preserves all four native arguments and v0.
 * release resets failed on every exit/rebuild; initial static state is zero. */
#ifdef __mips__
__attribute__((naked,used)) unsigned title_common(unsigned a,unsigned b,unsigned c,unsigned d){
 __asm__ volatile(".set noreorder\naddiu $sp,$sp,-24\nsw $ra,20($sp)\njalr $t9\nnop\nsw $v0,16($sp)\njal release\nnop\nlw $v0,16($sp)\nlw $ra,20($sp)\naddiu $sp,$sp,24\njr $ra\nnop\n.set reorder");
}
__attribute__((naked,used)) unsigned title_run(unsigned a,unsigned b,unsigned c,unsigned d){
 __asm__ volatile(".set noreorder\nlui $t9,0x801d\nori $t9,$t9,0x4460\nj title_common\nnop\n.set reorder");
}
__attribute__((naked,used)) unsigned continue_run(unsigned a,unsigned b,unsigned c,unsigned d){
 __asm__ volatile(".set noreorder\nlui $t9,0x801d\nori $t9,$t9,0x4be4\nj title_common\nnop\n.set reorder");
}

#else
/* Host-only geometry tests never invoke native entry points. */
unsigned title_run(unsigned a,unsigned b,unsigned c,unsigned d){return a+b+c+d;}
unsigned continue_run(unsigned a,unsigned b,unsigned c,unsigned d){return a+b+c+d;}
#endif
