#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "status_text_runs.h"
static struct cc_sr_context c;
static void sprite(unsigned uv,int x,int y,unsigned w,unsigned h){uint32_t p[]={0x64808080,(uint16_t)x|((uint32_t)(uint16_t)y<<16),0x2c200000|uv,w|(h<<16)};assert(cc_sr_add(&c,p,4,8));}
int main(int argc,char**argv){setbuf(stdout,NULL);c.mode=1;
 cc_sr_reset(&c);sprite(0x2a7,54,196,10,15);sprite(0x2b4,69,196,9,15);assert(cc_sr_finish(&c));assert(!strcmp(c.line[0].text,"A B"));
 cc_sr_reset(&c);sprite(0x2b4,65,196,9,15);sprite(0x2a7,54,196,10,15);assert(cc_sr_finish(&c));assert(!strcmp(c.line[0].text,"AB"));
 cc_sr_reset(&c);sprite(0x2a7,54,196,10,15);sprite(0x2b4,66,196,9,15);assert(!cc_sr_finish(&c));
 cc_sr_reset(&c);sprite(0xffff,54,196,10,15);assert(!cc_sr_finish(&c));
 cc_sr_reset(&c);sprite(0x2a7,54,196,10,15);sprite(0xe2c,65,208,3,3);assert(cc_sr_finish(&c));assert(!strcmp(c.line[0].text,"A."));
 cc_sr_reset(&c);sprite(0x2a7,54,196,10,15);sprite(0x2a7,54,196,10,15);assert(!cc_sr_finish(&c));
 c.mode=2;cc_sr_reset(&c);sprite(0x2a7,300,47,10,15);sprite(0x2b4,457,47,9,15);assert(cc_sr_finish(&c));assert(c.lines==2);assert(!strcmp(c.line[0].text,"A"));assert(!strcmp(c.line[1].text,"B"));
 cc_sr_reset(&c);uint32_t icon[]={0x64808080,326u|(47u<<16),0x2c2083b3,16u|(17u<<16)};assert(!cc_sr_add(&c,icon,4,8));assert(!c.failed);
 cc_sr_reset(&c);for(unsigned i=0;i<33;i++)sprite(0x2a7,300,20+10*i,10,15);assert(!cc_sr_finish(&c));assert(c.failed);
 cc_sr_reset(&c);for(unsigned i=0;i<40;i++)sprite(0x2a7,40+11*i,47,10,15);assert(!cc_sr_finish(&c));assert(c.failed);
 c.mode=7;cc_sr_reset(&c);assert(!cc_sr_add(&c,icon,4,8));assert(!c.failed);sprite(0x2a7,261,344,10,15);sprite(0x2b4,297,344,9,15);assert(cc_sr_finish(&c));assert(c.lines==2);
 c.mode=7;cc_sr_reset(&c);sprite(0x0233,415,344,4,16);assert(cc_sr_finish(&c));assert(!strcmp(c.line[0].text,"/"));cc_sr_reset(&c);sprite(0x0233,415,344,4,19);assert(!cc_sr_finish(&c));
 c.mode=3;cc_sr_reset(&c);sprite(0x2a7,300,400,10,15);sprite(0x2b4,315,400,9,15);assert(cc_sr_finish(&c));assert(!strcmp(c.line[0].text,"A B"));
 c.mode=1;cc_sr_reset(&c);uint32_t outside[]={0x64808080,300u|(400u<<16),0x2c2002a7,10u|(15u<<16)};assert(!cc_sr_add(&c,outside,4,8));assert(!cc_sr_finish(&c));
 uint8_t*ram=calloc(1,0x200000);assert(ram);assert(!cc_sr_scan(&c,ram,0x200000,0x80000000));assert(!cc_sr_scan(&c,ram,0x200000,0x801fffff));assert(!cc_sr_scan(&c,ram,32,0x80000000));
 if(argc>1){FILE*f=fopen(argv[1],"rb");assert(f);assert(fread(ram,1,0x200000,f)==0x200000);fclose(f);uint32_t head=cc_sr_u32(ram,0x1f405c)+0x86c;
  if(argc>2)c.mode=atoi(argv[2]);
  int ok=cc_sr_scan(&c,ram,0x200000,head);printf("runtime success=%d glyphs=%u lines=%u failed=%u\n",ok,c.count,c.lines,c.failed);
  for(unsigned i=0;i<c.lines;i++)printf("%d,%d: %s\n",c.line[i].x,c.line[i].y,c.line[i].text);
  assert(ok);if(c.mode==1){assert(c.lines==8);assert(!strcmp(c.line[0].text,"Serge"));}
 }
 free(ram);puts("PASS");return 0;
}
