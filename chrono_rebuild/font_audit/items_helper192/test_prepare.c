#define _GNU_SOURCE
#define CC_HOST_TEST
#include <sys/mman.h>
#include <assert.h>
#include <string.h>
#include <stdio.h>
#include "helper.c"
int main(void){
 unsigned char*ram=mmap((void*)0x80000000,0x200000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);assert(ram==(void*)0x80000000);
 memset(ram+0x72580,6,128);*(uint32_t*)(ram+0x712d8)=0x100;
 struct cc_sr_context c={0};c.lines=4;
 strcpy(c.line[0].text,"Small name");c.line[0].length=strlen(c.line[0].text);c.line[0].x=75;c.line[0].y=46;
 for(unsigned i=1;i<4;i++){strcpy(c.line[i].text,"Sample words");c.line[i].length=12;c.line[i].x=246;c.line[i].y=334+24*(i-1);c.line[i].rgb=0xffffff;}
 uint32_t *p=(uint32_t*)(ram+0x100000);
 for(unsigned i=0;i<3;i++){uint32_t*q=p+10*i;q[0]=(9u<<24)|(i==2?0xffffff:0x100000+40*(i+1));q[1]=0x2cffffff;q[2]=246|((334+24*i)<<16);q[3]=0x2c200000;}
 helper_prepare(4,p,&c,1);assert(active&&wrap.rows&&runs==&c);
 helper_prepare(1,p,&c,1);assert(!active&&!done);
 helper_prepare(4,p,&c,1);assert(active);helper_prepare(4,p,&c,0);assert(!active);
 *(uint32_t*)(ram+0x712d8)=0x101;helper_prepare(4,p,&c,1);assert(!active);*(uint32_t*)(ram+0x712d8)=0x100;
 c.line[0].x=220;helper_prepare(4,p,&c,1);assert(!active);c.line[0].x=75;
 p[11]=0xe3000000;helper_prepare(4,p,&c,1);assert(!active);p[11]=0x2cffffff;
 helper_prepare(4,p,&c,1);assert(active);
 uint32_t in[9]={0x2c808080,238|(318u<<16),0x34f60000,248|(318u<<16),0x006d0000,238|(338u<<16),0,248|(338u<<16),0},out[9];memcpy(out,in,sizeof out);
 for(unsigned i=0;i<4;i++){unsigned j=1+2*i;out[j]=(in[j]&65535)|((in[j]>>17)<<16);}helper_border(in,out,9);
 for(unsigned i=0;i<4;i++)assert((out[1+2*i]>>16)==(in[1+2*i]>>17)-11);
 in[2]=0x30380000;memcpy(out,in,sizeof out);helper_border(in,out,9);assert(memcmp(in,out,sizeof out)==0);
 struct cc_sr_context profile={0};profile.lines=1;profile.line[0].x=48;profile.line[0].y=200;strcpy(profile.line[0].text,"Profile");profile.line[0].length=7;helper_prepare(1,p,&profile,1);assert(active==2); uint16_t font[128*11]={0};unsigned char adv[128];memset(adv,6,sizeof adv);uint32_t packets[100];struct hr_context h={packets,packets+100,0,font,adv,0};assert(helper_text(&h,profile.line[0].text,48,100,0,1,1));assert(h.end_x==48+7*9);h.out=packets;h.last=0;assert(helper_text(&h,"Profile",60,100,0,1,1));assert(h.end_x==60+7*6);
 memset(profile.line[0].text,'A',20);profile.line[0].length=20;helper_prepare(1,p,&profile,1);assert(!active);
 strcpy(profile.line[0].text,"Sample words");profile.line[0].length=12;profile.line[0].x=257;profile.line[0].y=358;helper_prepare(3,p,&profile,1);assert(active==3);h.out=packets;h.last=0;assert(helper_text(&h,profile.line[0].text,257,179,0,1,1));assert(h.end_x==259+12*9);profile.line[0].x=400;helper_prepare(3,p,&profile,1);assert(active==3);memset(profile.line[0].text,'A',30);profile.line[0].length=30;helper_prepare(3,p,&profile,1);assert(!active);
 strcpy(profile.line[0].text,"Serge");profile.line[0].length=5;profile.line[0].x=48;profile.line[0].y=50;helper_prepare(1,p,&profile,1);assert(active==2);h.out=packets;h.last=0;assert(helper_text(&h,profile.line[0].text,48,23,0,1,1));assert(h.end_x==93);
 h.out=packets;h.last=0;assert(helper_text(&h,"Member's Condition",381,12,0,1,1));assert(h.end_x==496);h.out=packets;h.last=0;assert(helper_text(&h,"Member's Condition",380,12,0,1,1));assert(h.end_x==488);
 h.out=packets;h.last=0;assert(helper_text(&h,"STAMINA RECOVERY",69,67,0,1,1));assert(h.end_x==69+16*7);h.out=packets;h.last=0;assert(helper_text(&h,"STAMINA RECOVERY",68,67,0,1,1));assert(h.end_x==68+16*6);
 struct hp_metric rejected={91,92,93};assert(!hp_metric(0,0,&rejected));assert(rejected.advance==91&&rejected.lo==92&&rejected.hi==93);
 munmap(ram,0x200000);puts("synthetic host mapped-RAM prepare/clear/fallback/epoch/name-fit/border PASS; no guest state or game bytes");
}
