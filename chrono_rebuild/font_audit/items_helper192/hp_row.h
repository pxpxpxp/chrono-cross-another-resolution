#ifndef CC_HP_ROW_H
#define CC_HP_ROW_H
#include <stdint.h>
/* Status-only caller: bound original OT, maintain texture page and clip epoch.
 * id is original packet address, unique/stable within this frame. No RAM reads. */
struct hp_metric {int advance,lo,hi;};
typedef int(*hp_metric_fn)(void*,unsigned,struct hp_metric*);
struct hp_digit {uintptr_t id;int16_t x;unsigned char ch;};
struct hp_plan {unsigned failed,ready,epoch,seen,mask[2];uintptr_t token[4];struct hp_digit d[2][3];int16_t hp_x,innate_x,slash_x,circle_x;};
static const uint16_t hp_uv[10]={0x172,0x17c,0x185,0x190,0x198,0x1a3,0x1ad,0x1b7,0x1c1,0x1ca};
static const unsigned char hp_dw[10]={9,7,9,8,10,9,9,9,9,9};
static void hp_reset(struct hp_plan*g){g->failed=g->ready=g->seen=g->mask[0]=g->mask[1]=0;for(unsigned i=0;i<4;i++)g->token[i]=0;}
/* Returns0 unrelated,1 classified row packet (including rejection). Only
 * source71/73,x45..214 are reserved. A partial row never becomes ready. */
static __attribute__((noinline,minsize)) int hp_add(struct hp_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(n<2)return 0;int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);
 if(x<45||x>=215||(y!=71&&y!=73))return 0;
 if(g->failed)return 1;
 unsigned op=p[0]>>24;if(!id||(op!=0x64&&op!=0x2c)||n!=(op==0x64?4u:9u)){g->failed=1;return 1;}
 int w=op==0x64?(p[3]&65535):(int16_t)p[3]-x,h=op==0x64?(p[3]>>16):(int16_t)(p[5]>>16)-y;
 if(op==0x2c){page=p[4]>>16;if((int16_t)(p[3]>>16)!=y||(int16_t)p[5]!=x||(int16_t)p[7]!=x+w||(int16_t)(p[7]>>16)!=y+h){g->failed=1;return 1;}}
 unsigned uv=p[2]&65535,cl=p[2]>>16;page&=511;
 if(g->seen&&g->epoch!=epoch){g->failed=1;return 1;}g->epoch=epoch;g->seen=1;
 for(unsigned i=0;i<4;i++)if(g->token[i]==id){g->failed=1;return 1;}
 for(unsigned a=0;a<2;a++)for(unsigned b=0;b<3;b++)if((g->mask[a]&(1u<<b))&&g->d[a][b].id==id){g->failed=1;return 1;}
 unsigned k=4;
 if(x==49&&y==71&&uv==0x1d9&&cl==0x34f6&&page==0x6d&&w==22&&h==12)k=0;
 if(x==167&&y==73&&uv==0x66ca&&cl==0x1832&&page==0x6c&&w==35&&h==9)k=1;
 if(x==115&&y==71&&uv==0x1d3&&cl==0x34f6&&page==0x6d&&w==5&&h==12)k=2;
 if(x==204&&y==73&&uv==0x14a7&&cl==0x34f6&&page==0x6d&&w==10&&h==11)k=3;
 if(k<4){if(g->token[k])g->failed=1;else g->token[k]=id;return 1;}
 unsigned digit;for(digit=0;digit<10&&hp_uv[digit]!=uv;digit++);
 if(digit==10||y!=71||cl!=0x34f6||page!=0x6d||h!=12||w!=hp_dw[digit]){g->failed=1;return 1;}
 int bx=x-(digit==1);unsigned field=bx>=126;int right=field?150:102,delta=right-bx;
 if(delta<0||delta>24||delta%12){g->failed=1;return 1;}unsigned slot=(unsigned)delta/12;
 if(g->mask[field]&(1u<<slot)){g->failed=1;return 1;}
 g->mask[field]|=1u<<slot;g->d[field][slot]=(struct hp_digit){id,0,(unsigned char)('0'+digit)};return 1;
}
static int hp_m(hp_metric_fn fn,void*ctx,unsigned c,struct hp_metric*m){return fn(ctx,c,m)&&m->advance>0&&m->advance<=24&&m->lo>=0&&m->lo<m->hi&&m->hi<=m->advance;}
static __attribute__((noinline,minsize)) int hp_word(hp_metric_fn fn,void*ctx,const char*s,int*lo,int*hi){int pen=0;*lo=999;*hi=0;for(unsigned i=0;s[i];i++){struct hp_metric m;if(i>=8||!hp_m(fn,ctx,(unsigned char)s[i],&m))return 0;if(pen+m.lo<*lo)*lo=pen+m.lo;*hi=pen+m.hi;pen+=m.advance;}return *hi>*lo;}
/* Fixed frame [48,213), right anchored icon [202,212). Independent source
 * packet order/color retained; no text batching or original mutation. */
static int hp_finish_bounded(struct hp_plan*g,hp_metric_fn fn,void*ctx,int circle_x){
 g->ready=0;if(g->failed||!g->seen)return 0;for(unsigned i=0;i<4;i++)if(!g->token[i])return 0;
 for(unsigned f=0;f<2;f++)if(g->mask[f]!=1&&g->mask[f]!=3&&g->mask[f]!=7)return 0;
 int lo,hi;if(!hp_word(fn,ctx,"INNATE",&lo,&hi))return 0;if(circle_x!=202&&circle_x!=224&&circle_x!=246)return 0;g->circle_x=circle_x;g->innate_x=circle_x-2-hi;int innate_lo=g->innate_x+lo;
 if(!hp_word(fn,ctx,"HP",&lo,&hi))return 0;g->hp_x=48-lo;int pen=g->hp_x+hi+2,first=1,lastink=pen;
 for(unsigned f=0;f<2;f++){
  for(int j=2;j>=0;j--)if(g->mask[f]&(1u<<j)){
   struct hp_metric m;if(!hp_m(fn,ctx,g->d[f][j].ch,&m))return 0;
   if(first){pen-=m.lo;first=0;}
   g->d[f][j].x=(int16_t)pen;lastink=pen+m.hi;pen+=m.advance;
  }
  if(!f){/* Preserve exact original5px slash artwork, with2px ink gaps. */g->slash_x=(int16_t)(lastink+2);pen=g->slash_x+5+2;first=1;}
 }
 if(lastink+2>innate_lo||g->hp_x<0||g->innate_x<48)return 0;g->ready=1;return 1;
}
static int hp_finish(struct hp_plan*g,hp_metric_fn fn,void*ctx){return hp_finish_bounded(g,fn,ctx,202);}
/* Exact source-id action: labels/digits use original color and y34; slash/circle keep native artwork;
 * circle translates copied primitive X only, preserves texture/palette/Y.
 * Return0 unmatched/fallback;1=text HP,2=INNATE,3=slash,4=circle,5=digit. */
static unsigned hp_action(const struct hp_plan*g,uintptr_t id,int*x,unsigned*ch){
 if(!g->ready||!id)return 0;for(unsigned i=0;i<4;i++)if(id==g->token[i]){*x=i==0?g->hp_x:i==1?g->innate_x:i==2?g->slash_x:g->circle_x;return i+1;}
 for(unsigned f=0;f<2;f++)for(unsigned j=0;j<3;j++)if((g->mask[f]&(1u<<j))&&id==g->d[f][j].id){*x=g->d[f][j].x;*ch=g->d[f][j].ch;return 5;}return 0;
}
/* Main helper_text receives normalized source anchors, not packet identity.
 * Match only exact labels/one-char digits at Status internal34. */
static int hp_equal(const char*a,const char*b){for(unsigned i=0;i<8;i++){if(a[i]!=b[i])return 0;if(!a[i])return 1;}return 0;}
static int hp_text_x(const struct hp_plan*g,const char*s,int sx,int y,int*outx){
 if(!g->ready||!s||y!=34)return 0;
 if(sx==49&&hp_equal(s,"HP")){*outx=g->hp_x;return 1;}
 if(sx==167&&hp_equal(s,"INNATE")){*outx=g->innate_x;return 1;}
 if(!s[0]||s[1])return 0;
 for(unsigned f=0;f<2;f++)for(unsigned j=0;j<3;j++)if((g->mask[f]&(1u<<j))&&sx==(f?138:94)-8*(int)j&&(unsigned char)s[0]==g->d[f][j].ch){*outx=g->d[f][j].x;return 1;}
 return 0;
}
/* Call AFTER cc_packet with its returned output count, not original n.
 * Move only copied source-identified slash/circle, no font/art replacement.
 * Preserve Y and every non-coordinate word, including palette/colors/UVs. */
static int hp_move_copy(const struct hp_plan*g,uintptr_t id,uint32_t*out,unsigned out_n){
 if(!g->ready||!id||out_n!=9||(out[0]>>24)!=0x2c)return 0;
 int x;if(id==g->token[2])x=g->slash_x;else if(id==g->token[3])x=g->circle_x;else return 0;
 int oldx=(int16_t)out[1],dx=x-oldx;
 for(unsigned j=1;j<=7;j+=2)out[j]=(out[j]&0xffff0000u)|(uint16_t)((int16_t)out[j]+dx);
 return 1;
}
#endif
