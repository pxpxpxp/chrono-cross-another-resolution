#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "panel_probe.c"
int main(int n,char**v){assert(n==2);unsigned char*b=malloc(0x200000);FILE*f=fopen(v[1],"rb");assert(f&&fread(b,1,0x200000,f)==0x200000);fclose(f);unsigned lo[]={0x1cad4c,0x1cb1d4,0x1cb42c},cnt[]={26,15,15};
for(unsigned bank=0;bank<2;bank++){struct panel c;memset(&c,0xa5,sizeof c);panel_reset(&c);for(unsigned j=0;j<3;j++)for(unsigned k=0;k<cnt[j];k++){unsigned o=lo[j]+40*k+bank*0x3e80;panel_add(&c,o,(U*)(b+o));}assert(panel_finish(&c,1,1));assert(!panel_finish(&c,0,1));assert(!panel_finish(&c,1,0));panel_add(&c,lo[0],(U*)(b+lo[0]+bank*0x3e80));assert(!panel_finish(&c,1,1));}
for(unsigned missing=0;missing<56;missing++){struct panel c;panel_reset(&c);unsigned i=0;for(unsigned j=0;j<3;j++)for(unsigned k=0;k<cnt[j];k++,i++)if(i!=missing)panel_add(&c,lo[j]+40*k,(U*)(b+lo[j]+40*k));assert(!panel_finish(&c,1,1));}
free(b);puts("PASS both actual buffers,56 omissions,duplicate,terminal andepoch failure");}
