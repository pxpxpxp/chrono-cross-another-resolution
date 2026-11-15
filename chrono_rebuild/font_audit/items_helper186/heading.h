#ifndef CC_HEADING178_H
#define CC_HEADING178_H
#include <stdint.h>
struct ht_plan{unsigned failed,mask,epoch,seen,ready,kind;int x[2];};
static const struct ht_spec{uint16_t uv,x,y;unsigned char w,h,n;}ht_specs[]={
 {0x5508,381,25,109,10,9},{0x5f08,387,25,103,10,9},{0x4b84,437,25,53,10,9},{0x3ab7,411,25,71,10,9},
 {0x5576,343,25,83,10,9},{0x14b1,426,25,64,10,9},{0x5f70,357,25,114,10,4},{0x4cba,471,26,19,9,9}};
static const char*const ht_texts[]={"Member's Condition","Change Equipment","Key Items","Configuration","MEMORY CARD","Operations","Allocate / Use Elements",""};
static int ht_equal(const char*a,const char*b){if(!a||!b)return 0;for(unsigned i=0;i<24;i++){if(a[i]!=b[i])return 0;if(!a[i])return 1;}return 0;}
static void ht_reset(struct ht_plan*g){g->failed=g->mask=g->seen=g->ready=0;}
static int ht_add(struct ht_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch){
 if(!p||n<3||(p[2]>>16)!=0x34f6)return 0;unsigned x=p[1]&65535,y=p[1]>>16;if(x<300||x>490||y<25||y>26)return 0;
 unsigned i;for(i=0;i<8;i++)if((p[2]&65535)==ht_specs[i].uv)break;if(i==8){g->failed=1;return 1;}const struct ht_spec*s=&ht_specs[i];
 if(n!=s->n||x!=s->x||y!=s->y||(p[0]>>24)!=(n==9?0x2c:0x64)){g->failed=1;return 1;}
 if(n==9){page=p[4]>>16;if(p[3]!=((uint32_t)y<<16|(x+s->w))||p[5]!=((uint32_t)(y+s->h)<<16|x)||p[7]!=((uint32_t)(y+s->h)<<16|(x+s->w))){g->failed=1;return 1;}}
 else if(p[3]!=((uint32_t)s->h<<16|s->w)){g->failed=1;return 1;}
 if((page&511)!=0x6d||(g->mask&(1u<<i))||(g->seen&&g->epoch!=epoch)){g->failed=1;return 1;}g->seen=1;g->epoch=epoch;g->mask|=1u<<i;return 1;
}
typedef unsigned(*ht_advance)(void*,unsigned);
static int ht_width(const char*s,ht_advance fn,void*v){unsigned w=0;for(unsigned i=0;i<24;i++){if(!s[i])return w;unsigned a=fn(v,(unsigned char)s[i]);if(!a||a>24)return -1;w+=a;}return -1;}
static int ht_finish(struct ht_plan*g,int complete,ht_advance fn,void*v){g->ready=0;if(!complete||g->failed)return 0;unsigned i;if(g->mask==48)i=4;else if(g->mask==192)i=6;else{for(i=0;i<4;i++)if(g->mask==(1u<<i))break;if(i==4)return 0;}
 int a=ht_width(ht_texts[i],fn,v),b=0,space=0;if(a<=0)return 0;if(i==4){b=ht_width(ht_texts[5],fn,v);space=fn(v,' ');if(b<=0||space<1||space>24)return 0;}if(a+b+space>246)return 0;
 g->kind=i;g->x[0]=496-a-b-space;g->x[1]=496-b;return g->ready=1;
}
/* Call only mode0, scale1. Both genuine fragments keep their source color and
 * order; this function never suppresses Operations or batches primitives. */
static int ht_place(const struct ht_plan*g,const char*s,int x,int y,int*nx,int*ny){if(!g->ready||y!=0)return 0;unsigned i=g->kind;if(i==4&&x==426&&ht_equal(s,ht_texts[5])){*nx=g->x[1];*ny=9;return 1;}int anchor=i==0?374:ht_specs[i].x;if(x==anchor&&ht_equal(s,ht_texts[i])){*nx=g->x[0];*ny=9;return 1;}return 0;}
#endif
