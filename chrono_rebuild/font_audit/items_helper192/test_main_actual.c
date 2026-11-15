#define _GNU_SOURCE
#define CC_HOST_TEST
#include <sys/mman.h>
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include "helper.c"
extern int cc_profile_scan(struct cc_sr_context*,const uint8_t*,unsigned,uint32_t,unsigned);
int main(int ac,char**av){assert(ac==2);unsigned char*r=mmap((void*)0x80000000,0x200000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);assert(r==(void*)0x80000000);FILE*f=fopen(av[1],"rb");assert(f&&fread(r,1,0x200000,f)==0x200000);fclose(f);unsigned char owned[8192];struct cc_sr_context*c=(void*)owned;unsigned root=0x80083784;assert(cc_profile_scan(c,r,0x200000,root,0));assert(helper_prepare(0,(void*)(uintptr_t)root,c,1)==7);assert(cards->ready==7);
for(unsigned i=0;i<c->lines;i++){struct cc_sr_line*l=&c->line[i];unsigned k=(l->y-50)/84;uint32_t out[8192];struct hr_context ctx={out,out+8192,0,(void*)0x800567d0,(void*)0x80072580,0};assert(helper_text(&ctx,l->text,l->x,12+44*k,0xffffff,1,1));int lo=999,hi=0;for(uint32_t*p=out;p<ctx.out;p+=4){int y=(int16_t)(p[2]>>16);int h=p[3]>>16;if(y<lo)lo=y;if(y+h>hi)hi=y+h;}printf("card%u name bounds y%d..%d divider%d\n",k,lo,hi,33+42*k);assert(hi<=33+42*k&&lo>=22+42*k);}
assert(helper_prepare(0,(void*)(uintptr_t)0x8007f6f4,c,0)==0);assert(!cards->ready);munmap(r,0x200000);puts("actual guarded3card prepare, name/divider pixels, fail-closed reset PASS; host only");}
