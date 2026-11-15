#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <assert.h>
#include <string.h>
#define LM_PER_CALL 1
#include "../items_helper187/lower_main.h"
#include "../items_helper169/renderer.h"
static unsigned char ram[2097152];
static unsigned emitted_bytes;
static unsigned u(unsigned a){a&=0x1fffff;assert(a<=sizeof ram-4);return ram[a]|(unsigned)ram[a+1]<<8|(unsigned)ram[a+2]<<16|(unsigned)ram[a+3]<<24;}
static int metric(void*v,unsigned c,struct lm_metric*m){unsigned k=encode(c);if(!k)return 0;unsigned char*adv=ram+0x72580;unsigned a=(adv[k-32]*8+2)/5;m->advance=a;m->lo=99;m->hi=0;m->top=99;m->bottom=0;if(c==' '){m->lo=m->hi=m->top=m->bottom=0;return 1;}
 for(unsigned y=0;y<11;y++){unsigned bits=u(0x567d0+22*(k-32)+2*y)&65535;unsigned x=0;while(x<11){if(!(bits&(0x8000>>x))){x++;continue;}unsigned first=x;while(x<11&&(bits&(0x8000>>x)))x++;int l=first*8/5,r=l+((x-first)*8+2)/5;if(l<m->lo)m->lo=l;if(r>m->hi)m->hi=r;if((int)y<m->top)m->top=y;if((int)y+1>m->bottom)m->bottom=y+1;}}
 return m->hi>m->lo;}
static void render(const char*s,int x,int y,int lo,int hi,int top,int bottom){uint32_t out[4098];out[0]=out[4097]=0xdeadbeef;struct hr_context c={out+1,out+4097,0,(void*)(ram+0x567d0),ram+0x72580,0};assert(hr_text(&c,s,x,y,0x90a0b0,1,8));for(uint32_t*p=out+1;p<c.out;p+=4){int xx=(int16_t)p[2],yy=(int16_t)(p[2]>>16);assert(xx>=lo&&xx+(int)(p[3]&65535)<=hi&&yy>=top&&yy+(int)(p[3]>>16)<=bottom);assert((p[1]&0xffffff)==0x90a0b0);}assert(out[0]==0xdeadbeef&&out[4097]==0xdeadbeef);emitted_bytes+=(unsigned)(c.out-out-1)*4;}
int main(int ac,char**av){assert(ac==2||ac==3);FILE*f=fopen(av[1],"rb");assert(f&&fread(ram,1,sizeof ram,f)==sizeof ram);fclose(f);unsigned a=ac==3?strtoul(av[2],0,0):0x80083784,page=0,epoch=0,done=0;struct lm_plan g;struct lm_lines lines={0};lm_reset(&g);
 for(unsigned hops=0;hops<4096;hops++){assert(a>=0x80000000&&a<=0x801ffffc&&!(a&3));unsigned tag=u(a),n=tag>>24;assert((a&0x1fffff)+4+4*n<=sizeof ram);uint32_t p[255];for(unsigned j=0;j<n;j++)p[j]=u(a+4+4*j);if(n){unsigned op=p[0]>>24;if(op==0xe1)page=p[0]&511;if(op>=0xe3&&op<=0xe6)epoch++;lm_add(&g,p,n,page,epoch,a+4);lm_line_add(&lines,p,n,page,a+4);}if(tag&0x800000){done=1;break;}a=0x80000000|(tag&0xffffff);}
 printf("masks fixed%x clock%x coins%x stars%x/%x failed%u\n",g.fixed,g.clock,g.coins,g.star[0],g.star[1],g.failed);assert(lm_finish_bounded(&g,done,metric,0,190));printf("native %s x%d; %s x%d; %s x%d\n",g.time,g.time_x,g.stars,g.star_x,g.gold,g.gold_x);
 int ll,hh,tt,bb;assert(lm_word(metric,0,g.time,&ll,&hh,&tt,&bb));printf("time actual inkX%d..%d exclusive, L1 starts222\n",g.time_x+ll,g.time_x+hh);for(unsigned dd=0;dd<10;dd++){struct lm_plan q=g;for(unsigned z=0;z<7;z++)q.clock_ch[z]=48+dd;assert(lm_finish(&q,1,metric,0));assert(lm_word(metric,0,q.time,&ll,&hh,&tt,&bb));printf("all%u time end%d\n",dd,q.time_x+hh);}int nx,ny;char digit[2]={0,0};assert(lm_place(&g,"Time",107,191,&nx,&ny)&&nx==g.time_x&&ny==183);
 const int cx[]={148,156,164,180,188,204,212};
 for(unsigned i=0;i<7;i++){digit[0]=g.clock_ch[i];assert(lm_place(&g,digit,cx[i]+(digit[0]=='1'),191,&nx,&ny)&&nx==g.time_pos[5+i+(i>=3)+(i>=5)]&&ny==183);}
 for(unsigned i=0;i<g.gold_len;i++){digit[0]=g.coin_ch[i];assert(lm_place(&g,digit,204-8*i+(digit[0]=='1'),200,&nx,&ny)&&nx==g.gold_pos[g.gold_len-1-i]&&ny==195);}
 for(unsigned f=0;f<2;f++)for(unsigned i=0;i<g.star_len[f];i++){digit[0]=g.star_ch[f][i];assert(lm_place(&g,digit,(f?90:56)-12*i+(digit[0]=='1'),196,&nx,&ny)&&nx==g.star_pos[(f?g.star_len[0]+1:0)+g.star_len[f]-1-i]&&ny==195);}
 assert(lm_place(&g,"G",213,200,&nx,&ny)&&nx==g.gold_pos[g.gold_len]);assert(lm_place(&g,"/",68,196,&nx,&ny)&&nx==g.star_pos[g.star_len[0]]);
 assert(lm_place(&g,":",173,191,&nx,&ny)&&nx==g.time_pos[8]);assert(lm_place(&g,":",197,191,&nx,&ny)&&nx==g.time_pos[11]);
 assert(!lm_place(&g,"TimeX",107,191,&nx,&ny)&&!lm_place(&g,"G",212,200,&nx,&ny)&&!lm_place(&g,"/",68,195,&nx,&ny));
 puts("actual per-call anchors, full-string positions and neighbor guards PASS");
 render(g.time,g.time_x,183,30,223,183,194);render(g.stars,g.star_x,195,46,g.gold_x-8,195,206);render(g.gold,g.gold_x,195,g.gold_x,223,195,206);
 printf("actual threefooterfields emitted%u bytes (wholeGPUgraphnotmeasured)\n",emitted_bytes);
 struct lm_plan bad=g;bad.clock^=1;assert(!lm_finish(&bad,1,metric,0));bad=g;bad.coins=5;assert(!lm_finish(&bad,1,metric,0));bad=g;bad.fixed^=1;assert(!lm_finish(&bad,1,metric,0));bad=g;assert(!lm_finish(&bad,0,metric,0));bad=g;bad.failed=1;assert(!lm_finish(&bad,1,metric,0));
 uint32_t raw[9];for(unsigned j=0;j<9;j++)raw[j]=u(g.clock_id[0]+4*j);unsigned n=u(g.clock_id[0]-4)>>24;
 bad=g;lm_add(&bad,raw,n,0x6d,g.epoch,g.clock_id[0]);assert(bad.failed);
 bad=g;lm_add(&bad,raw,n,0x6d,g.epoch+1,g.clock_id[0]);assert(bad.failed);
 lm_reset(&bad);uint32_t save=raw[2];raw[2]^=1;lm_add(&bad,raw,n,0x6d,0,1);assert(bad.failed);raw[2]=save;
 lm_reset(&bad);lm_add(&bad,raw,n,0x6c,0,1);/* quadownsitsownpage; mutate exactquadpage next */
 if(n==9){lm_reset(&bad);raw[4]^=0x10000;lm_add(&bad,raw,n,0x6d,0,1);assert(bad.failed);raw[4]^=0x10000;}
 bad=g;raw[0]^=1;lm_add(&bad,raw,n,0x6d,g.epoch,99);assert(bad.failed);
 puts("raw unknownUV/page/duplicate/color/epoch guards PASS");
 assert(lm_field(&g,g.fixed_id[10])==0);for(unsigned i=0;i<7;i++)assert(lm_field(&g,g.clock_id[i])==1);for(unsigned i=0;i<9;i++)if(g.coins&(1u<<i))assert(lm_field(&g,g.coin_id[i])==3);assert(lm_field(&g,g.fixed_id[9])==2);assert(!lm_field(&g,1));
 unsigned pass=0,fail=0;for(unsigned digits=1;digits<=9;digits++)for(unsigned num=0;num<10;num++){bad=g;bad.coins=(1u<<digits)-1;for(unsigned i=0;i<digits;i++)bad.coin_ch[i]='0'+num;if(lm_finish(&bad,1,metric,0)){pass++;render(bad.gold,bad.gold_x,195,bad.gold_x,223,195,206);}else fail++;}
 printf("90currencywidthcases fit%u fallback%u; allactualbounds/canaries/missingguards PASS\n",pass,fail);
}
