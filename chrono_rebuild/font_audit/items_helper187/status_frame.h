#ifndef STATUS_FRAME183_H
#define STATUS_FRAME183_H
#include <stdint.h>
struct sf_spec{uint16_t uv,x,y;unsigned char w,h,n,tw,th; signed char dl,dr;};
static const struct sf_spec sf_specs[]={
{0x113,42,42,8,8,9,8,8,-22,-22},
{0x11c,50,42,8,8,4,8,8,-22,-21},
{0x11c,58,42,8,8,4,8,8,-21,-20},
{0x11c,66,42,8,8,4,8,8,-20,-18},
{0x11c,74,42,8,8,4,8,8,-18,-17},
{0x11c,82,42,8,8,4,8,8,-17,-15},
{0x11c,90,42,8,8,4,8,8,-15,-14},
{0x11c,98,42,8,8,4,8,8,-14,-12},
{0x11c,106,42,8,8,4,8,8,-12,-11},
{0x11c,114,42,8,8,4,8,8,-11,-9},
{0x11c,122,42,8,8,4,8,8,-9,-8},
{0x11c,130,42,8,8,4,8,8,-8,-6},
{0x11c,138,42,8,8,4,8,8,-6,-5},
{0x11c,146,42,8,8,4,8,8,-5,-3},
{0x11c,154,42,8,8,4,8,8,-3,-2},
{0x11c,162,42,8,8,4,8,8,-2,0},
{0x137,170,42,8,8,9,8,8,0,0},
{0x140,178,42,8,8,4,8,8,0,0},
{0x140,186,42,8,8,4,8,8,0,0},
{0x140,194,42,8,8,4,8,8,0,0},
{0x149,202,42,8,8,9,8,8,0,0},
{0x12e,210,42,8,8,4,8,8,0,0},
{0xa01,42,50,3,96,9,3,96,-22,-22},
{0x152,170,50,2,14,4,2,14,0,0},
{0x152,206,50,2,14,4,2,14,0,0},
{0xa01,215,50,3,96,9,3,96,0,0},
{0xa37,170,64,8,8,9,8,8,0,0},
{0xa40,178,64,8,8,4,8,8,0,0},
{0xa40,186,64,8,8,4,8,8,0,0},
{0xa40,194,64,8,8,4,8,8,0,0},
{0xa49,202,64,8,8,9,8,8,0,0},
{0x1158,50,66,96,2,4,96,2,-22,0},
{0x1255,45,133,128,2,9,128,2,-22,0},
{0x1258,173,133,42,2,4,42,2,0,0},
{0x5801,42,146,3,18,9,3,18,-22,-22},
{0x5801,215,146,3,18,9,3,18,0,0},
{0xa13,42,164,8,8,9,8,8,-22,-22},
{0xa25,210,164,8,8,9,8,8,0,0},
{0x1055,50,169,128,3,9,128,3,-22,0},
{0x1058,178,169,32,3,4,32,3,0,0},
{0x101,42,180,8,8,9,8,8,-22,-22},
{0x105d,90,180,120,3,9,120,3,4,0},
{0x125,210,180,8,8,9,8,8,0,0},
{0x125d,90,186,120,2,9,120,2,4,0},
{0xa01,42,188,3,96,9,3,96,-22,-22},
{0xa01,215,188,3,96,9,3,96,0,0},
{0x1001,42,284,3,72,9,3,72,-22,-22},
{0x1001,215,284,3,72,9,3,72,0,0},
{0xa13,42,356,8,8,9,8,8,-22,-22},
{0xa25,210,356,8,8,9,8,8,0,0},
{0x1055,50,361,128,3,9,128,3,-22,0},
{0x1058,178,361,32,3,4,32,3,0,0}
};
#define SF_COUNT (sizeof(sf_specs)/sizeof(sf_specs[0]))
struct sf_plan{unsigned failed,ready,epoch,mask[2];uintptr_t id[SF_COUNT];};
static void sf_reset(struct sf_plan*g){g->failed=g->ready=g->mask[0]=g->mask[1]=0;}
static int sf_add(struct sf_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(n<3)return 0;unsigned i;for(i=0;i<SF_COUNT;i++)if(p[1]==((uint32_t)sf_specs[i].y<<16|sf_specs[i].x))break;
 if(i==SF_COUNT)return 0;const struct sf_spec*s=sf_specs+i;unsigned op=p[0]>>24;
 if(!id||n!=s->n||op!=(n==4?0x64:0x2c)||p[2]!=(0x34f60000u|s->uv))goto bad;
 if(n==9){unsigned ur=(s->uv&0xff00)|((s->uv+s->tw)&255),vb=(s->uv+256*s->th)&0xff00;if((p[4]&65535)!=ur||(p[6]&65535)!=(vb|(s->uv&255))||(p[8]&65535)!=(vb|(ur&255)))goto bad;page=p[4]>>16;if(p[3]!=((uint32_t)s->y<<16|(s->x+s->w))||p[5]!=((uint32_t)(s->y+s->h)<<16|s->x)||p[7]!=((uint32_t)(s->y+s->h)<<16|(s->x+s->w)))goto bad;}else if(p[3]!=((uint32_t)s->h<<16|s->w))goto bad;
 if((page&511)!=0x6d||(g->mask[i/32]&(1u<<(i%32)))||((g->mask[0]||g->mask[1])&&g->epoch!=epoch))goto bad;
 g->epoch=epoch;g->mask[i/32]|=1u<<(i%32);g->id[i]=id;return 1;
 bad:g->failed=1;return 1;
}
static unsigned sf_finish(struct sf_plan*g,unsigned mode,int complete){g->ready=0;if(mode!=1||!complete||g->failed||g->mask[0]!=0xffffffffu||g->mask[1]!=((1u<<(SF_COUNT-32))-1))return 0;return g->ready=1;}
static int sf_move(const struct sf_plan*g,uintptr_t id,uint32_t*out,unsigned n){
 if(!g->ready||!id||!out||n!=9||(out[0]>>24)!=0x2c||(out[4]>>16&511)!=0x6d)return 0;
 unsigned i;for(i=0;i<SF_COUNT&&g->id[i]!=id;i++);if(i==SF_COUNT)return 0;const struct sf_spec*s=sf_specs+i;unsigned y=s->y/2,b=(s->y+s->h)/2,x=s->x;
 unsigned ur=(s->uv&0xff00)|((s->uv+s->tw)&255),vb=(s->uv+256*s->th)&0xff00;if((out[4]&65535)!=ur||(out[6]&65535)!=(vb|(s->uv&255))||(out[8]&65535)!=(vb|(ur&255)))return 0;
 if(out[2]!=(0x34f60000u|s->uv)||out[1]!=(y<<16|x)||out[3]!=(y<<16|(x+s->w))||out[5]!=(b<<16|x)||out[7]!=(b<<16|(x+s->w)))return 0;
 if(!s->dl&&!s->dr)return 0;if(s->uv==0x1158){y++;b++;}
 out[1]=(y<<16)|(x+s->dl);out[5]=(b<<16)|(x+s->dl);out[3]=(y<<16)|(x+s->w+s->dr);out[7]=(b<<16)|(x+s->w+s->dr);return 1;
}
#endif
