#define _GNU_SOURCE
#define CC_HOST_TEST
#include <sys/mman.h>
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "../items_helper192/helper.c"
#undef stats
#include "single.h"
#define CC_PARTY
#include "../integration192/menu_transform.h"
extern int cc_profile_scan(struct cc_sr_context*,const uint8_t*,unsigned,uint32_t,unsigned);
int main(int ac,char**av){assert(ac==2);printf("sizes ms%zu shared%zu tail%zu\n",sizeof(struct ms_plan),sizeof(union shared_type),sizeof(struct helper_tail));unsigned char*r=mmap((void*)0x80000000,0x200000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);assert(r==(void*)0x80000000);FILE*f=fopen(av[1],"rb");assert(f&&fread(r,1,0x200000,f)==0x200000);fclose(f);unsigned char owned[12288];struct cc_sr_context*c=(void*)owned;unsigned roots[]={0x80083784,0x8007f6f4};int found=0;
for(unsigned q=0;q<2;q++){memset(owned,0,sizeof(owned));if(!cc_profile_scan(c,r,0x200000,roots[q],0))continue;unsigned ready=helper_prepare(0,(void*)(uintptr_t)roots[q],c,1);printf("root%x mask%u wide%u grid%u\n",roots[q],ready,cards->ready,wide->ready);if(cards->ready!=1||wide->ready!=1)continue;struct ms_plan p;struct ms_clip clip={0,0,512,240,0,0,1};assert(ms_prepare(&p,cards,wide,grid,&clip,1,wide_metric,0));for(unsigned k=0;k<6;k++)printf("%s label%d value%d y%d\n",sg_labels[k],p.lx[k],p.dx[k][cards->card[0].stats.f[k].count-1],p.dy[k]);
const struct mc_card*t=&cards->card[0];
for(unsigned f=0;f<6;f++){for(unsigned j=0;j<=t->stats.f[f].count;j++){char digit[2]={0};const char*str;int sx,sy=34+11*(f/3),nx=0,ny=0;unsigned role=0;static const signed char shift[6]={0,-1,-7,0,-3,-2};if(j==t->stats.f[f].count){str=sg_labels[f];sx=208+sg_lx[f]+shift[f];}else{const struct sg_digit*d=&t->stats.f[f].digit[j];digit[0]=d->ch;str=digit;sx=208+d->sx+(f%3==1?-4-(d->ch=='1'):0);}assert(ms_text(&p,cards,str,sx,sy,&nx,&ny,&role)&&role==14);uint32_t pixels[8194];pixels[0]=0x1234;pixels[8193]=0x5678;struct hr_context hc={pixels+1,pixels+8193,0,(void*)0x800567d0,(void*)0x80072580,0};assert(hr_text(&hc,str,nx,ny,0xffffff,1,role));for(uint32_t*z=pixels+1;z<hc.out;z+=4){int xx=(int16_t)z[2],yy=(int16_t)(z[2]>>16);assert(xx>=250&&xx+(z[3]&65535)<=506&&yy>=21&&yy+(z[3]>>16)<=116);}assert(pixels[0]==0x1234&&pixels[8193]==0x5678);}}
struct wc_plan duplicate;wc_reset(&duplicate);for(unsigned i=0;i<36;i++){const uint32_t*in=(void*)wide->id[0][i];wc_add(&duplicate,in,in[-1]>>24,0x6d,wide->epoch[0],(uintptr_t)in);}const uint32_t*in=(void*)wide->id[0][0];wc_add(&duplicate,in,in[-1]>>24,0x6d,wide->epoch[0],(uintptr_t)in);assert(duplicate.failed);
cc_status_view=0;cc_main_ready=1;
for(unsigned z=0;z<36;z++){const uint32_t*in=(void*)wide->id[0][z];unsigned n=in[-1]>>24;uint32_t out[16];cc_tpage=0x6d;unsigned k=cc_packet(in,n,out,0);int rc=ms_frame(&p,wide,(uintptr_t)in,out,k);if(rc!=1)printf("frame%u failed n%u k%u\n",z,n,k);assert(rc==1);}
for(unsigned z=0;z<15;z++){uintptr_t id=z<13?grid->id[0][z]:cards->card[0].hp.token[z-11];if(!id)continue;const uint32_t*in=(void*)id;unsigned n=in[-1]>>24;uint32_t out[16];cc_tpage=z<13?0x0d:0x6d;unsigned k=cc_packet(in,n,out,0);int rc=ms_art(&p,cards,grid,id,out,k);if(rc!=1)printf("art%u failed n%u k%u xy%x uv%x %x %x %x\n",z,n,k,out[1],out[2],out[4],out[6],out[8]);assert(rc==1);}
found++;}
assert(found);puts("actual RAM plans accepted with explicit SYNTHETIC full-screen clip; NOT inherited clip proof");}
