/* Chrono Cross: Another Resolution - research RAM hook only.
 * Not validated for delivery; scratch lifetime and menus beyond naming unknown. */
#include "menu_transform.h"
#ifndef CC_DIAG
#define CC_DIAG 0x80173f00
#endif
#define PTR(a) ((uint32_t*)(uintptr_t)(a))
static uint32_t *last,*scratch,*limit;
static unsigned bank;
/* Research lifetime: allocate once, alternate two bounded packet banks.
 * Exit cleanup still required before a persistent patch may be delivered. */
static int acquire_scratch(void){
 if(scratch)return 1;
 uint32_t h=*PTR(0x8007ee48);int found=0;
 for(unsigned n=0;n<1024;n++){
  if(h<0x80010000||h>0x801ffff8||(h&3))break;
  uint32_t *p=PTR(h),next=p[0],meta=p[1];
  if(((meta>>21)&7)==0&&next>h+8&&next-h-8>=0x18008)found=1;
  uint32_t prev=0x80000000|((meta&0x1fffff)<<2);
  if(prev==h||prev<0x80010000||prev>=h)break;
  h=prev;
 }
 if(!found)return 0;
 scratch=((uint32_t*(*)(unsigned,unsigned,unsigned))0x8003d8f4)(0x18000,1,2);
 return scratch!=0;
}
static uint32_t *emit_rect(uint32_t*out,int x,int y,int w,unsigned color){
 if(out+4>=limit)return 0;
 if(last)*last=(*last&0xff000000)|((uintptr_t)out&0xffffff);
 out[0]=0x03ffffff;out[1]=0x60000000|color;
 out[2]=(uint16_t)x|((uint32_t)(uint16_t)y<<16);out[3]=(1u<<16)|w;
 last=out;return out+4;
}
static unsigned encode(unsigned c){
 if(c>='0'&&c<='9')return 0x28+c-'0';
 if(c>='A'&&c<='Z')return 0x32+c-'A';
 if(c>='a'&&c<='z')return 0x4c+c-'a';
 if(c=='.')return 0x72;
 if(c==' ')return 0x20;
 return 0;
}
static unsigned color(unsigned raw){unsigned out=0;for(int i=0;i<3;i++){unsigned q=(raw>>(i*8))&255;q=q*2>255?255:q*2;out|=q<<(i*8);}return out;}
static const uint16_t *font(unsigned c){unsigned k=encode(c);return k?(const uint16_t*)(0x800567d0+(k-32)*22):0;}
static uint32_t *text(uint32_t*out,const char*s,int x,int y,unsigned color){
 while(*s){unsigned c=(unsigned char)*s++,k=encode(c);const uint16_t*g=font(c);
  if(g){for(int row=0;row<11;row++){unsigned bits=g[row];int col=0;
   while(col<11){if(!(bits&(0x8000u>>col))){col++;continue;}int firstcol=col;
    while(col<11&&(bits&(0x8000u>>col)))col++;
    out=emit_rect(out,x+firstcol,y+row,col-firstcol,color);if(!out)return 0;
   }}x+=((const unsigned char*)0x80072580)[k-32];
  }
 }
 return out;
}
static unsigned replacement(uint32_t xy){
 int x=(int16_t)xy,y=(int16_t)(xy>>16);
 if(x>=150&&x<=438&&(x-150)%32==0&&y>=50&&y<=266&&(y-50)%24==0){
  int row=(y-50)/24,col=(x-150)/32,index=(row%3)*10+col;
  if(row<3)return index<26?'A'+index:' ';
  if(row<6)return index<26?'a'+index:' ';
  if(row==6)return '0'+col;
  return ' ';
 }
 if(y==320&&x>=132&&x<=212&&(x-132)%16==0){
  unsigned code=PTR(0x801d63e0)[(x-132)/16];
  if(code>=32&&code<111)return ((const unsigned char*)0x801d61b4)[code-32];
 }
 return 0;
}
uint32_t *cc_draw_impl(uint32_t *head) {
 uint32_t *original=head;
#ifdef CC_PERSIST
 *PTR(0x800a9504)=0x0c075a20; /* Install only while naming overlay owns wrapper. */
#endif
 if(!acquire_scratch()){PTR(CC_DIAG)[0]=3;return original;}
 uint32_t *out=scratch+(bank++&1)*0x3000,*first=out;
 limit=out+0x3000;
 PTR(CC_DIAG)[3]=(uintptr_t)scratch;
 unsigned count=0,labels=0;last=0;cc_tpage=0;PTR(CC_DIAG)[0]=0;
 while (((uintptr_t)head & 0x800000)==0 && count++<2048) {
  uint32_t tag=*head; unsigned n=tag>>24;
  if(n) {
   if(n>255||out+257>=limit)return original;
   unsigned op=head[1]>>24,clut=(n>=3)?head[3]>>16:0;
   int px=(int16_t)head[2],py=(int16_t)(head[2]>>16);
   int label=-1;
   if(op==0x2c && clut==0x2c20 && px>=68&&px<=221 && py>=376&&py<=388)label=0;
   if(op==0x2c && clut==0x36b6 && px==130&&py==303)label=1;
   unsigned tv=(head[3]>>8)&255;
   if((op==0x2c||op==0x64)&&clut==0x34f6&&px>=256&&px<=380&&py>=352&&py<=397&&tv>=33&&tv<=74)label=2+(py-352)/16;
   if(label>=0 && label<5){
    if(!(labels&(1u<<label))){
     labels|=1u<<label;
     static const char*const strings[]={"Please select a name...","Name","Change name","Confirm","Default"};
     static const int xs[]={68,130,274,265,256},ys[]={185,149,172,184,196};
     unsigned raw=head[1]&0xffffff,color=0;
     for(int c=0;c<3;c++){unsigned q=(raw>>(c*8))&255;q=q*2>255?255:q*2;color|=q<<(c*8);}
     out=text(out,strings[label],xs[label],ys[label],color);
     if(!out){PTR(CC_DIAG)[0]=1;return original;}
    }
    goto next;
   }
   unsigned ch=(n==3&&(head[1]>>24)==0x7c)?replacement(head[2]):0;
   const uint16_t*glyph=font(ch);
   if(glyph){
    int x=(int16_t)head[2],source_y=(int16_t)(head[2]>>16),y=source_y>>1;
    int scale=source_y==320?1:2; /* Six name cells advance 16px; never draw 22px into them. */
    for(int shadow=0;shadow>=0;shadow--)for(int row=0;row<11;row++){
     unsigned bits=glyph[row];int col=0;
     while(col<11){if(!(bits&(0x8000u>>col))){col++;continue;}
      int firstcol=col;while(col<11&&(bits&(0x8000u>>col)))col++;
      out=emit_rect(out,x+firstcol*scale+shadow,y+row+shadow,(col-firstcol)*scale,shadow?0x202020:color(head[1]));
      if(!out){PTR(CC_DIAG)[0]=2;return original;}
     }
    }
   }else if(ch!=' '){
    int k=cc_packet(head+1,n,out+1);
    if(last)*last=(*last&0xff000000)|((uintptr_t)out&0xffffff);
    *out=((uint32_t)k<<24)|0xffffff;last=out;out+=1+k;
   }
  }
next:
  head=PTR(0x80000000|(tag&0x1fffff));
  if((tag&0x800000)!=0)break;
 }
 PTR(CC_DIAG)[1]=(uintptr_t)out-(uintptr_t)first;PTR(CC_DIAG)[2]=labels;
 return last?first:original;
}
__asm__(".section .text.entry,\"ax\",@progbits\n"
".set noreorder\n.globl cc_draw\ncc_draw:\n"
"addiu $sp,$sp,-24\nsw $ra,20($sp)\nsw $gp,16($sp)\n"
"jal cc_draw_impl\nnop\nlw $gp,16($sp)\nmove $a0,$v0\nbeq $v0,$zero,1f\nnop\njal 0x800125a4\nnop\n1:\nlw $ra,20($sp)\nnop\njr $ra\naddiu $sp,$sp,24\n");
void cc_cleanup(void){
 uint32_t *p=scratch;scratch=0;
 *PTR(0x800a9504)=0x0c00f541;
  /* Restore original cleanup call before transient code disappears. */
 if(p)((void(*)(void*))0x8003d504)(p);
}
__asm__(".section .text.cleanup,\"ax\",@progbits\n"
".set noreorder\n.globl cc_free\ncc_free:\n"
"addiu $sp,$sp,-32\nsw $ra,28($sp)\nsw $gp,24($sp)\nsw $a0,20($sp)\n"
"jal cc_cleanup\nnop\nlw $gp,24($sp)\nlw $a0,20($sp)\nlw $ra,28($sp)\n"
"addiu $sp,$sp,32\nj 0x8003d504\nnop\n");
