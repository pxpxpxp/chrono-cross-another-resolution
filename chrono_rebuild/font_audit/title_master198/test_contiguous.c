#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "panel_contiguous.c"
int main(int argc,char**argv){assert(argc==2);unsigned char*b=malloc(0x200000);FILE*f=fopen(argv[1],"rb");assert(f&&fread(b,1,0x200000,f)==0x200000);fclose(f);
assert(sizeof(struct panel)==20);
for(unsigned bank=0;bank<2;bank++){
 unsigned base=0x1cad4c+bank*0x3e80;
 for(int missing=-1;missing<59;missing++){
  struct panel c;memset(&c,0xa5,sizeof c);panel_reset(&c);
  for(int i=58;i>=0;i--)if(i!=missing)panel_add(&c,base+40*i,(U*)(b+base+40*i));
  assert(!!panel_finish(&c,1,1)==(missing<0));
  if(missing<0){for(unsigned i=0;i<59;i++)assert(panel_id(&c,i)==base+40*i);assert(!panel_id(&c,59));assert(!panel_finish(&c,0,1));assert(!panel_finish(&c,1,0));}
 }
 struct panel c;panel_reset(&c);for(unsigned i=0;i<59;i++)panel_add(&c,base+40*i,(U*)(b+base+40*i));
 panel_add(&c,base+40*26,(U*)(b+base+40*26));assert(!panel_finish(&c,1,1));
 panel_reset(&c);for(unsigned i=0;i<59;i++)panel_add(&c,base+40*i+(i==30?4:0),(U*)(b+base+40*i));assert(!panel_finish(&c,1,1));
}
free(b);puts("PASS20Bstate;bothbanks59complete,118omissions,dotsduplicates,noncontiguousIDs,terminal/epochfailure");}
