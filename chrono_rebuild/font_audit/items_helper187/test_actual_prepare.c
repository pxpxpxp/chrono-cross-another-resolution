#define _GNU_SOURCE
#define CC_HOST_TEST
#include <sys/mman.h>
#include <stdio.h>
#include <assert.h>
#include "helper.c"
int main(int argc,char**argv){assert(argc==2);unsigned char*r=mmap((void*)0x80000000,0x200000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);assert(r==(void*)0x80000000);FILE*f=fopen(argv[1],"rb");assert(f&&fread(r,1,0x200000,f)==0x200000);fclose(f);sg_reset(&stats);uint32_t h=*(uint32_t*)(r+0x1f405c)+0x86c;prepare_stats((const uint32_t*)(uintptr_t)h);assert(stats.ready);for(unsigned i=0;i<6;i++){int x=-1;assert(sg_place(&stats,sg_labels[i],sg_lx[i],i<3?45:56,metric,0,&x));assert(x==stats.f[i].label_x);if(i>=3)assert(!sg_place(&stats,sg_labels[i],sg_lx[i],55,metric,0,&x));}for(unsigned i=0;i<6;i++)printf("%s x%d value%d\n",sg_labels[i],stats.f[i].label_x,stats.f[i].value_x);munmap(r,0x200000);}
