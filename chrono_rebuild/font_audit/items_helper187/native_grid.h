#ifndef NATIVE_GRID167_H
#define NATIVE_GRID167_H
#include <stdint.h>
/* Original innate-grid artwork only. No bitmap copies, colors or UV changes.
 * Parent main-card readiness must already be valid; lattice is conservatively
 * restricted to the observed13-cell native card layout. Unknownlayouts fallback. */
struct ng_plan {unsigned failed,ready,mask[3],epoch[3];uintptr_t id[3][13];};
static void ng_reset(struct ng_plan*g){g->failed=g->ready=0;for(unsigned c=0;c<3;c++){g->mask[c]=0;for(unsigned i=0;i<13;i++)g->id[c][i]=0;}}
static int ng_slot(int x,int y,unsigned*c,unsigned*i){
 if(y<58||y>230)return 0;unsigned k=(unsigned)(y-58)/84;int yy=y-84*k,xx=x-16*k-381;
 if(k>2||xx<0||xx>16||(xx&3)||(yy!=58&&yy!=60&&yy!=62))return 0;
 unsigned col=(unsigned)xx/4,row=(unsigned)(yy-58)/2;if(col==4&&row!=1)return 0;*c=k;*i=col<4?3*col+row:12;return 1;
}
static int ng_add(struct ng_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(!p||n<3||p[2]!=0x36f6b0f0)return 0;
 if(n!=4||(p[0]>>24)!=0x64||(page&511)!=0x0d||p[3]!=0x00030005||!id){g->failed=1;return 1;}
 unsigned c,i;if(!ng_slot((int16_t)p[1],(int16_t)(p[1]>>16),&c,&i)){g->failed=1;return 1;}
 if((g->mask[c]&&(g->epoch[c]!=epoch))||(g->mask[c]&(1u<<i))){g->failed=1;return 1;}
 g->mask[c]|=1u<<i;g->epoch[c]=epoch;g->id[c][i]=id;return 1;
}
static unsigned ng_finish(struct ng_plan*g,unsigned main_ready,int complete){
 g->ready=0;if(!complete||g->failed||(main_ready!=1&&main_ready!=3&&main_ready!=7))return 0;
 /* Original128 natural single-Serge graphs contain exactly three middle-row
  * cells. Accept only this complete observed singleton signature, never an
  * arbitrary subset of the 13-cell dream layout. All packet guards remain. */
 if(main_ready==1&&g->mask[0]==0x92&&g->mask[1]==0&&g->mask[2]==0)return g->ready=1;
 for(unsigned c=0;c<3;c++)if(g->mask[c]!=((main_ready&(1u<<c))?8191u:0u))return 0;
 return g->ready=main_ready;
}
/* copied result of ordinary half-height transform, never an original command.
 * Exact outputshape/UV validation prevents acting on stale/reused tokens.
 * Return1 changed,0 untouched. Call only while wholecard gate remains ready. */
static int ng_move(const struct ng_plan*g,uintptr_t id,uint32_t*out,unsigned n){
 if(!g->ready||!out||!id||n!=9||(out[0]>>24)!=0x2c||out[2]!=0x36f6b0f0||(out[4]>>16&511)!=0x0d||
 (out[4]&65535)!=0xb0f5||out[6]!=0xb3f0||out[8]!=0xb3f5)return 0;
 unsigned c,i;for(c=0;c<3;c++)if(g->ready&(1u<<c)){for(i=0;i<13&&g->id[c][i]!=id;i++);if(i<13)break;}if(c==3)return 0;
 unsigned col=i<12?i/3:4,row=i<12?i%3:1;int x=381+16*c+4*col,y=29+42*c+row;
 if(out[1]!=((uint32_t)y<<16|(unsigned)x)||out[3]!=((uint32_t)y<<16|(unsigned)(x+5))||out[5]!=((uint32_t)(y+1)<<16|(unsigned)x)||out[7]!=((uint32_t)(y+1)<<16|(unsigned)(x+5)))return 0;
 unsigned target=25+42*c+2*row;
 out[1]=(out[1]&65535)|(target<<16);out[3]=(out[3]&65535)|(target<<16);
 out[5]=(out[5]&65535)|((target+3)<<16);out[7]=(out[7]&65535)|((target+3)<<16);return 1;
}
#endif
