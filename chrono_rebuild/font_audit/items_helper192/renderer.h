/* Isolated explicit-context renderer; source-only prototype, not active128. */
#ifndef CC_HELPER_RENDERER_H
#define CC_HELPER_RENDERER_H
#include <stdint.h>
struct hr_context {uint32_t *out,*limit,*last; const uint16_t *font; const unsigned char *advance;int end_x;};
static unsigned encode(unsigned c){static const unsigned char map[]={32,103,104,116,0,106,107,115,33,34,0,0,36,35,38,39,40,41,42,43,44,45,46,47,48,49,109,0,0,102,0,110,0,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,0,0,0,0,0,0,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101};return c>=32&&c<=122?map[c-32]:0;}

static unsigned hr_small_row(const uint16_t*g,unsigned ch,unsigned row){static const unsigned char map[4][9]={{0,0x81,3,4,5,0x86,8,9,10},{0,0x81,3,4,5,6,7,0x88,10},{0,1,2,3,0xc4,7,8,9,10},{0,0x81,3,0x84,6,7,8,9,10}};unsigned kind=ch=='!'||ch=='s'?1:ch=='%'?2:ch=='e'?3:0;unsigned z=map[kind][row],q=z&15;unsigned bits=g[q];if(z&128)bits|=g[q+1];if(z&64)bits|=g[q+2];return bits;}
static unsigned hr_eight_row(const uint16_t*g,unsigned ch,unsigned row){unsigned merge=ch=='%'?4:ch=='S'?3:1;return row==merge?(g[merge]|g[merge+1]):g[row+(row>merge)];}
/* ratio is1 for historical rendering,8 for Items8/5. Scale remains historical.
 * Font/context belong to caller; helper retains no pointer beyond call. */
static int hr_text(struct hr_context*c,const char*s,int x,int y,unsigned rgb,unsigned scale,unsigned ratio){
 if(!c||!s||!c->out||!c->limit||!c->font||!c->advance||(ratio!=1&&ratio!=8&&ratio!=3&&ratio!=9&&ratio!=10&&ratio!=11&&ratio!=14)||!scale||scale>2)return 0;
 for(unsigned chars=0;*s;chars++){
  if(chars==160)return 0;
  unsigned ch=(unsigned char)*s++;unsigned k=encode(ch);if(!k)return 0;
  const uint16_t*g=c->font+(k-32)*11;uint16_t small[10];unsigned rows=11;if(ratio==14){rows=10;for(unsigned j=0;j<rows;j++)small[j]=hr_eight_row(g,ch,j);g=small;}else if(ratio==11){rows=9;for(unsigned j=0;j<rows;j++)small[j]=hr_small_row(g,ch,j);g=small;}else if(ratio>=9){rows=ratio==9?9:10;static const unsigned char map[2][10]={{0,1,2,0x83,5,0x86,8,9,10,0},{0,0x81,3,4,5,6,7,8,9,10}};for(unsigned j=0;j<rows;j++){unsigned z=map[ratio-9][j],q=z&15;small[j]=g[q];if(z&128)small[j]|=g[q+1];}g=small;}
  for(unsigned row=0;row<rows;){unsigned bits=g[row],height=1;while(row+height<rows&&g[row+height]==bits)height++;
   unsigned scan=(bits&0xffe0u)<<16,col=0;
   while(scan){while(!(scan&0x80000000u)){scan<<=1;col++;}unsigned first=col;do{scan<<=1;col++;}while(scan&0x80000000u);
    int left=x+first*scale,right=x+col*scale;
    if(ratio==8||ratio==11){int gx=x;left=gx+first*scale*8/5;right=left+((col-first)*scale*8+2)/5;}
    if(ratio==14){left=x+first*scale*8/5;right=left+((col-first)*scale*8+2)/5;}
    if(ratio==9||ratio==10){left=x+first*9/8;right=left+((col-first)*9+4)/8;}
    if(ratio==3){left=x+first*scale*3/2;right=left+((col-first)*scale*3+1)/2;}
    if(c->out+4>=c->limit)return 0;
    if(c->last)*c->last=(*c->last&0xff000000)|((uintptr_t)c->out&0xffffff);
    c->out[0]=0x03ffffff;c->out[1]=0x60000000|(rgb&0xffffff);c->out[2]=(uint16_t)left|((uint32_t)(uint16_t)(y+row)<<16);c->out[3]=(height<<16)|(right-left);c->last=c->out;c->out+=4;
   }row+=height;
  }
  unsigned a=c->advance[k-32];if(a>11)return 0;x+=ratio==14?(a*scale*8+2)/5:(ratio==9||ratio==10)?(a*9+4)/8:ratio==3?a*scale*3/2:(ratio==8||ratio==11)?(a*scale*8+2)/5:a*scale;
 }
 c->end_x=x;return 1;
}
#endif
