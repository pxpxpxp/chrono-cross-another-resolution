/* Chrono Cross: Another Resolution. Metadata-only profile text reconstruction.
 * Callers must retain original packets unless cc_sr_finish returns success.
 * Context must be static/owned memory, not a large interrupt-stack object.
 * No allocation, game font pixels or dynamic RAM dereferences in this helper.
 */
#ifndef CC_STATUS_TEXT_RUNS_H
#define CC_STATUS_TEXT_RUNS_H
#include <stdint.h>
#define CC_SR_GLYPHS 320
#define CC_SR_LINES 32
#define CC_SR_CHARS 40
struct cc_sr_meta { uint16_t uv; uint8_t ch,w,h,offset; };
 #ifndef CC_SR_TYPES_ONLY
static const struct cc_sr_meta cc_sr_meta_table[]={
{0x41f4,34,5,7,0},
{0x4dfa,34,5,6,0},
{0x4101,61,8,11,0},
{0x410d,33,3,15,0},
{0x4157,63,7,15,0},
{0x4139,38,9,16,0},
{0x023a,48,7,16,0},
{0x0246,49,5,15,0},
{0x0250,50,7,15,0},
{0x025b,51,7,16,0},
{0x0266,52,7,15,0},
{0x0371,53,7,15,2},
{0x027c,54,7,16,0},
{0x0387,55,7,14,2},
{0x0292,56,7,16,0},
{0x029d,57,7,16,0},
{0x02a7,65,10,15,0},
{0x02b4,66,9,15,0},
{0x02c1,67,9,16,0},
{0x02cf,68,8,15,0},
{0x02dc,69,8,15,0},
{0x02e8,70,7,15,0},
{0x02f3,71,10,16,0},
{0x1702,72,8,15,0},
{0x170f,73,2,15,0},
{0x1715,74,7,16,0},
{0x1721,75,9,15,0},
{0x172e,76,8,15,0},
{0x173a,77,10,15,0},
{0x1748,78,8,15,0},
{0x1751,79,10,16,0},
{0x175f,80,8,15,0},
{0x176b,81,10,17,0},
{0x1779,82,10,15,0},
{0x1786,83,9,16,0},
{0x1792,84,8,15,0},
{0x179f,85,8,16,0},
{0x17ab,86,10,15,0},
{0x17b7,87,13,15,0},
{0x17c7,88,10,15,0},
{0x17d3,89,10,15,0},
{0x17e0,90,8,15,0},
{0x17ec,97,7,16,0},
{0x17f7,98,8,16,0},
{0x2c01,99,7,16,0},
{0x2c0c,100,8,16,0},
{0x2c18,101,7,16,0},
{0x2c22,102,6,15,0},
{0x2c2b,103,7,20,0},
{0x2c37,104,7,15,0},
{0x2c43,105,2,15,0},
{0x2c48,106,4,20,0},
{0x2c51,107,7,15,0},
{0x2c5c,108,3,15,0},
{0x2c63,109,11,15,0},
{0x2c73,110,7,15,0},
{0x2c7e,111,8,16,0},
{0x2c8a,112,8,19,0},
{0x2c95,113,8,19,0},
{0x2ca1,114,5,15,0},
{0x2caa,115,7,16,0},
{0x2cb4,116,5,16,1},
{0x2cbd,117,7,16,0},
{0x2cc8,118,7,15,0},
{0x2cd3,119,10,15,0},
{0x2ce1,120,7,15,0},
{0x2ceb,121,8,20,0},
{0x2cf7,122,6,15,0},
{0x414f,58,3,15,0},
{0x0201,40,4,19,0},
{0x0209,41,4,19,0},
{0x0233,47,4,16,0},
{0x4184,39,3,6,0},
{0x4115,34,5,6,0},
{0x0e2c,46,3,3,24},
{0x0d19,44,4,8,24},
{0x0a11,45,4,4,16},
};
#endif
struct cc_sr_glyph { int16_t x,y; uint16_t meta; uint32_t rgb; };
struct cc_sr_line { int16_t x,y,end_x; uint16_t length; uint32_t rgb; char text[CC_SR_CHARS]; };
struct cc_sr_context { unsigned count,lines,failed,mode; struct cc_sr_glyph glyph[CC_SR_GLYPHS]; struct cc_sr_line line[CC_SR_LINES]; };
static int cc_sr_preserved_icon(unsigned mode,unsigned uv){return ((mode==2||mode==7)&&uv==0x83b3)||(mode==8&&(uv==0x5510||uv==0x5600));}
static int cc_sr_region(unsigned mode,int x,int y){
 int lo=40,hi=500,top=20;
 switch(mode){
 case 8:hi=465;break;
 case 7:lo=250;break;
 case 6:hi=600;break;
 case 5:lo=70;hi=465;top=56;break;
 case 2:case 4:break;
 case 0:return x>=250&&x<=450&&((y>=48&&y<=68)||(y>=132&&y<=152)||(y>=216&&y<=236));
 default:if(mode==3&&x>=250&&x<=500&&y>=20&&y<=310)return 1;
 return x>=40&&x<=(mode==3?500:230)&&((y>=48&&y<=68)||(y>=190&&y<=(mode==3?430:355)));
 }
 return x>=lo&&x<=hi&&y>=top&&y<=430;
}
 #ifndef CC_SR_TYPES_ONLY
static void cc_sr_reset(struct cc_sr_context*c){c->count=c->lines=c->failed=0;}
/* Return1 iff packet belongs to the profile candidate set. Unknown/malformed
 * candidates poison the whole reconstruction, keeping originals intact. */
static __attribute__((noinline,minsize)) int cc_sr_add(struct cc_sr_context*c,const uint32_t*p,unsigned n,unsigned page){
 if(!p||n<3)return 0;
 unsigned op=p[0]>>24;
 if(op!=0x64&&op!=0x66&&op!=0x2c&&op!=0x2e)return 0;
 if((p[2]>>16)!=(c->mode==6?0x2c28:0x2c20))return 0;
 int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);
 if(!cc_sr_region(c->mode,x,y)||cc_sr_preserved_icon(c->mode,p[2]&65535))return 0;
 if(n<(op==0x64||op==0x66?4u:9u)){c->failed=1;return 1;}
 if(op==0x2c||op==0x2e)page=p[4]>>16;
 if((page&0x19f)!=(c->mode==6?10u:8u)){c->failed=1;return 1;}
 unsigned i;for(i=0;i<sizeof(cc_sr_meta_table)/sizeof(cc_sr_meta_table[0]);i++)if(cc_sr_meta_table[i].uv==(p[2]&65535))break;
 if(i==sizeof(cc_sr_meta_table)/sizeof(cc_sr_meta_table[0])||c->count==CC_SR_GLYPHS){c->failed=1;return 1;}
 const struct cc_sr_meta*m=&cc_sr_meta_table[i];
 int w,h;
 if(op==0x64||op==0x66){w=p[3]&65535;h=p[3]>>16;}
 else {w=(int16_t)p[3]-x;h=(int16_t)(p[5]>>16)-y;
  if((int16_t)(p[3]>>16)!=y||(int16_t)p[5]!=x||(int16_t)p[7]!=x+w||(int16_t)(p[7]>>16)!=y+h){c->failed=1;return 1;}}
 if(w!=m->w||h!=m->h){c->failed=1;return 1;}
 struct cc_sr_glyph*g=&c->glyph[c->count++];g->x=x+(m->offset&1);g->y=y-(m->offset>>1);g->meta=i;g->rgb=p[0]&0xffffff;
 return 1;
}
static int cc_sr_finish(struct cc_sr_context*c){
 if(c->failed||!c->count)return 0;
 /* Small bounded insertion sort: packets are linked in reverse render order. */
 for(unsigned i=1;i<c->count;i++){struct cc_sr_glyph g=c->glyph[i];unsigned j=i;
  while(j&&(c->glyph[j-1].y>g.y||(c->glyph[j-1].y==g.y&&c->glyph[j-1].x>g.x))){c->glyph[j]=c->glyph[j-1];j--;}
  c->glyph[j]=g;
 }
 c->lines=0;int next_x=0;
 for(unsigned i=0;i<c->count;i++){
  const struct cc_sr_glyph*g=&c->glyph[i];const struct cc_sr_meta*m=&cc_sr_meta_table[g->meta];struct cc_sr_line*l;
  if(!c->lines||c->line[c->lines-1].y!=g->y||(c->mode==8&&g->x-next_x>=12)||(c->mode==5&&g->y<=250&&((g->x>=278)!=(c->line[c->lines-1].x>=278)||(g->x>=376)!=(c->line[c->lines-1].x>=376)))||((c->mode==3||c->mode==4)&&((g->x>=240)!=(c->line[c->lines-1].x>=240)||(c->mode==3&&g->y<=310&&(g->x>=450)!=(c->line[c->lines-1].x>=450))))||((c->mode==2||c->mode==7)&&(g->x-next_x>32||(g->y==340&&g->x-next_x>=8)||((g->x-next_x)>=8&&(g->x-next_x)%4)||g->rgb!=c->line[c->lines-1].rgb))){
   if(c->lines==CC_SR_LINES){c->failed=1;return 0;}
   l=&c->line[c->lines++];l->x=g->x;l->y=g->y;l->rgb=g->rgb;l->length=0;next_x=g->x;
  }else l=&c->line[c->lines-1];
  int gap=g->x-next_x;
  /* Source ASCII renderer advances glyph xoffset+width+1, space=4.
   * Exact divisibility is deliberate: do not guess ambiguous punctuation,
   * mixed strings, differently colored runs or duplicated/shadow packets. */
  if(gap<0||gap%4||gap>32||g->rgb!=l->rgb){c->failed=1;return 0;}
  unsigned spaces=(unsigned)gap/4;
  if(l->length+spaces+1>=CC_SR_CHARS){c->failed=1;return 0;}
  while(spaces--)l->text[l->length++]=' ';
  l->text[l->length++]=(char)m->ch;l->text[l->length]=0;
  next_x=g->x-(m->offset&1)+m->w+1;l->end_x=next_x;
 }
 return 1;
}
/* Optional fully bounded RAM OT scanner. ram points to an immutable 2MiB
 * snapshot (or stable main-thread RAM); no direct host/game address casts.
 * Output0 means do not suppress ANY original glyph packets.
 */
/* Target RAM reader: scanner proves base and every offset aligned. */
#if (defined(__mips__) && defined(__MIPSEL__)) || defined(CC_SR_TEST_ALIGNED)
#define CC_SR_ALIGNED_READER 1
#endif
static uint32_t cc_sr_u32(const uint8_t*r,unsigned o){
#ifdef CC_SR_ALIGNED_READER
 uint32_t v;__builtin_memcpy(&v,__builtin_assume_aligned(r+o,4),4);return v;
#else
 return (uint32_t)r[o]|((uint32_t)r[o+1]<<8)|((uint32_t)r[o+2]<<16)|((uint32_t)r[o+3]<<24);
#endif
}
static int cc_sr_scan(struct cc_sr_context*c,const uint8_t*ram,unsigned bytes,uint32_t head){
 cc_sr_reset(c);if(!ram||bytes<0x200000)return 0;
#ifdef CC_SR_ALIGNED_READER
 if((uintptr_t)ram&3)return 0;
#endif
 unsigned page=0;
 for(unsigned hops=0;hops<4096;hops++){
  if(head<0x80000000||head>0x801ffffc||(head&3))return 0;
  unsigned o=head&0x1fffff;uint32_t tag=cc_sr_u32(ram,o);unsigned n=tag>>24;
  if(n>(bytes-o-4)/4)return 0;
  uint32_t p[9];unsigned copy=n<9?n:9;
  for(unsigned i=0;i<copy;i++)p[i]=cc_sr_u32(ram,o+4+i*4);
  if(n&&p[0]>>24==0xe1)page=p[0]&511;
  if(n>=9&&((p[0]>>24)==0x2c||(p[0]>>24)==0x2e))page=p[4]>>16;
  if(copy)cc_sr_add(c,p,copy,page);
  if(tag&0x800000)return cc_sr_finish(c);
  if((tag&0xffffff)>0x1ffffc||(tag&3))return 0;
  head=0x80000000|(tag&0xffffff);
 }
 return 0;
}
#endif /* implementation */
#endif
