#include <stdint.h>
typedef uint32_t U;
struct panel { U base,seen[2];unsigned bad,ready; };
struct shape { uint16_t uv;uint8_t w,h; };
static const struct shape shape[]={{0x1786,9,16},{0x2dc,8,15},{0x172e,8,15},{0x2c1,9,16},{0x1792,8,15},{0x2a7,10,15},{0x173a,10,15},{0x1751,10,16},{0x1779,10,15},{0x17d3,10,15},{0x2cf,8,15},{0x179f,8,16},{0x246,5,15},{0x250,7,15}};
static const uint16_t xs[]={146,156,165,174,183,193,206,221,232,241,252,263,274,289,299,310,321,334,344,353,364,377,386,401,410,420,274,285,294,305,316,327,342,352,363,374,387,397,406,417,430,274,285,294,305,316,327,342,352,363,374,387,397,406,417,430};
static const uint8_t glyph[]={0,1,2,1,3,4,5,6,1,6,7,8,9,3,5,8,10,0,2,7,4,4,7,11,0,1,6,1,6,7,8,9,3,5,8,10,0,2,7,4,12,6,1,6,7,8,9,3,5,8,10,0,2,7,4,13};
void panel_reset(struct panel*c){c->base=0;c->seen[0]=c->seen[1]=c->bad=c->ready=0;}
static void accept(struct panel*c,U id,unsigned i){
 U delta=40*i;if(id<delta || (id&3) || id>0x1fffd8){c->bad=1;return;}
 U base=id-delta;if((c->seen[0]|c->seen[1])&&c->base!=base){c->bad=1;return;}
 c->base=base;U mask=1u<<(i&31);if(c->seen[i>>5]&mask)c->bad=1;c->seen[i>>5]|=mask;
}
void panel_add(struct panel*c,U id,const U*p){
 if((p[1]>>24)!=0x2c || (p[3]>>16)!=0x2c3c)return;
 unsigned y=p[2]>>16,first,end;
 if(y==344){unsigned x=p[2]&65535;if(x<429||x>437||(x-429)%4){c->bad=1;return;}if((p[0]>>24)!=9||p[3]!=0x2c3c0e2cu||p[4]!=((344u<<16)|(x+3))||p[5]!=0xf0e2fu||p[6]!=((347u<<16)|x)||(p[7]&65535)!=0x112c||p[8]!=((347u<<16)|(x+3))||(p[9]&65535)!=0x112f){c->bad=1;return;}accept(c,id,26+(x-429)/4);return;}
 if(y==332){first=0;end=26;}else if(y==350){first=26;end=41;}else if(y==368){first=41;end=56;}else return;
 for(unsigned i=first;i<end;i++)if((p[2]&65535)==xs[i]){
  const struct shape*s=&shape[glyph[i]];U uv=s->uv,w=s->w,h=s->h,x=xs[i];
  if((p[0]>>24)!=9 || p[3]!=(0x2c3c0000|uv) || p[4]!=((y<<16)|(x+w)) || p[5]!=(0xf0000|(uv+w)) || p[6]!=(((y+h)<<16)|x) || (p[7]&65535)!=uv+(h<<8) || p[8]!=(((y+h)<<16)|(x+w)) || (p[9]&65535)!=uv+(h<<8)+w){c->bad=1;return;}
  accept(c,id,i+(i>=26?3:0));return;
 }c->bad=1;
}
unsigned panel_finish(struct panel*c,unsigned terminal,unsigned epoch_ok){return c->ready=terminal&&epoch_ok&&!c->bad&&c->seen[0]==0xffffffffu&&c->seen[1]==0x7ffffffu;}

U panel_id(const struct panel*c,unsigned i){return c->ready&&i<59?c->base+40*i:0;}
