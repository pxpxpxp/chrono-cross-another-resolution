#ifndef STATUS_GRID186_H
#define STATUS_GRID186_H
#include <stdint.h>
struct stg_plan{unsigned failed,ready,mask,epoch;uintptr_t id[3];};
static void stg_reset(struct stg_plan*g){g->failed=g->ready=g->mask=0;}
static int stg_add(struct stg_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(!p||n<3)return 0;unsigned x=p[1]&65535,y=p[1]>>16;
 if(p[2]!=0x36f6b0f0&&!(y==60&&x>=173&&x<=181))return 0;
 if(!id||n!=4||(p[0]>>24)!=0x64||p[2]!=0x36f6b0f0||(page&511)!=13||p[3]!=0x30005||y!=60||x<173||x>181||((x-173)&3))goto bad;
 unsigned i=(x-173)/4;if((g->mask&(1u<<i))||(g->mask&&g->epoch!=epoch))goto bad;g->epoch=epoch;g->mask|=1u<<i;g->id[i]=id;return 1;
 bad:g->failed=1;return 1;
}
static unsigned stg_finish(struct stg_plan*g,unsigned mode,int complete,int frame_ready){return g->ready=mode==1&&complete&&frame_ready&&!g->failed&&g->mask==7;}
static int stg_move(const struct stg_plan*g,uintptr_t id,uint32_t*p,unsigned n){
 if(!g->ready||!id||!p||n!=9||(p[0]>>24)!=0x2c||p[2]!=0x36f6b0f0||p[4]!=0x000db0f5||p[6]!=0xb3f0||p[8]!=0xb3f5)return 0;
 unsigned i;for(i=0;i<3&&g->id[i]!=id;i++);if(i==3)return 0;unsigned x=173+4*i;
 if(p[1]!=(30u<<16|x)||p[3]!=(30u<<16|(x+5))||p[5]!=(31u<<16|x)||p[7]!=(31u<<16|(x+5)))return 0;
 p[1]=(29u<<16)|x;p[3]=(29u<<16)|(x+5);p[5]=(32u<<16)|x;p[7]=(32u<<16)|(x+5);return 1;
}
#endif
