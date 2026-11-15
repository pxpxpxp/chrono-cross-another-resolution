#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include "grid.h"
#define CC_PARTY
#define CC_ALLOCATE_MODAL 0
#include "../integration185/menu_transform.h"
static unsigned char r[2097152];static unsigned u(unsigned a){uint32_t v;memcpy(&v,r+(a&0x1fffff),4);return v;}
int main(int ac,char**av){assert(ac==2);FILE*f=fopen(av[1],"rb");assert(f&&fread(r,1,sizeof r,f)==sizeof r);fclose(f);for(unsigned root=0;root<2;root++){struct stg_plan g;stg_reset(&g);unsigned a=root?0x80083784:0x8007f6f4,page=0,epoch=0,done=0;for(unsigned h=0;h<4096;h++){unsigned t=u(a),n=t>>24;uint32_t p[255];for(unsigned j=0;j<n;j++)p[j]=u(a+4+4*j);if(n){unsigned op=p[0]>>24;if(op==0xe1)page=p[0]&511;if(n==9&&(op==44||op==46))page=p[4]>>16;if(op>=0xe3&&op<=0xe6)epoch++;stg_add(&g,p,n,page,epoch,a+4);}if(t&0x800000){done=1;break;}a=0x80000000|(t&0xffffff);}assert(stg_finish(&g,1,done,1));cc_status_view=1;cc_main_ready=0;cc_tpage=13;
for(unsigned i=0;i<3;i++){uint32_t in[4],out[11],before[9];for(unsigned j=0;j<4;j++)in[j]=u(g.id[i]+4*j);out[0]=out[10]=0xabcd1234;assert(cc_packet(in,4,out+1,0)==9);memcpy(before,out+1,36);assert(stg_move(&g,g.id[i],out+1,9));assert(!stg_move(&g,g.id[i],out+1,9));for(unsigned j=0;j<9;j++)if(j==1||j==3||j==5||j==7){assert((out[j+1]&65535)==(before[j]&65535));assert((out[j+1]>>16)==(j<4?29:32));}else assert(out[j+1]==before[j]);assert(out[0]==0xabcd1234&&out[10]==0xabcd1234);
for(unsigned w=0;w<4;w++)for(unsigned bit=0;bit<32;bit++){struct stg_plan b=g;b.ready=0;b.mask^=1u<<i;uint32_t p[4];memcpy(p,in,16);p[w]^=1u<<bit;stg_add(&b,p,4,13,g.epoch,g.id[i]);assert(!!stg_finish(&b,1,1,1)==(w==0&&bit<24));}struct stg_plan b=g;stg_add(&b,in,4,13,g.epoch,g.id[i]);assert(b.failed);}
for(unsigned m=0;m<8;m++){struct stg_plan b=g;b.mask=m;assert(!!stg_finish(&b,1,1,1)==(m==7));}struct stg_plan b=g;assert(!stg_finish(&b,0,1,1));b=g;assert(!stg_finish(&b,1,0,1));b=g;assert(!stg_finish(&b,1,1,0));printf("root%u original3cells: exact native texture retained, Y30..31→29..32, bounds/canaries/malformed/wholemask/repeat PASS\n",root);}}
