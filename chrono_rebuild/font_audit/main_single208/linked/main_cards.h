#ifndef CC_MAIN_CARDS162_H
#define CC_MAIN_CARDS162_H
#include "hp_row.h"
#include "stat_groups.h"
/* Source-only adapter. Feed original commands, not transformed packets. Caller
 * proves bounded OT traversal/end, supplies texture page and clip epoch. */
struct mc_card {struct hp_plan hp;struct sg_plan stats;unsigned frame,name,epoch,seen;int name_x,name_sx;const char*name_text;};
struct mc_plan {unsigned failed,ready,mask;struct mc_card card[3];};
static void mc_reset(struct mc_plan*p){p->failed=p->ready=p->mask=0;for(unsigned c=0;c<3;c++){hp_reset(&p->card[c].hp);sg_reset(&p->card[c].stats);p->card[c].frame=p->card[c].name=p->card[c].seen=0;p->card[c].name_text=0;}}
static uint32_t mc_subxy(uint32_t xy,int dx,int dy){return (uint16_t)((int16_t)xy-dx)|((uint32_t)(uint16_t)((int16_t)(xy>>16)-dy)<<16);}
static int mc_add(struct mc_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(!p||n<2||n>255)return 0;int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);unsigned op=p[0]>>24;
 if(y<42||y>293)return 0;unsigned c=(unsigned)(y-42)/84;if(c>2)return 0;int dx=208+16*c,dy=84*c;
 if(x<dx+42||x>dx+218)return 0;
 /* Unknown op on a reserved HP/stat row cannot silently pass. */
 int ly=y-dy;unsigned relevant=ly==71||ly==73||ly==89||ly==105;
 if(op!=0x64&&op!=0x2c){if(relevant)g->failed=1;return relevant;}
 if(n!=(op==0x64?4u:9u)){if(relevant)g->failed=1;return relevant;}
 uint32_t q[9];for(unsigned i=0;i<n;i++)q[i]=p[i];q[1]=mc_subxy(q[1],dx,dy);
 int w,h;if(op==0x2c){
  for(unsigned i=3;i<=7;i+=2)q[i]=mc_subxy(q[i],dx,dy);
  int lx=(int16_t)q[1];w=(int16_t)q[3]-lx;h=(int16_t)(q[5]>>16)-ly;
  if((int16_t)(q[3]>>16)!=ly||(int16_t)q[5]!=lx||(int16_t)q[7]!=lx+w||(int16_t)(q[7]>>16)!=ly+h){if(relevant)g->failed=1;return relevant;}page=q[4]>>16;
 }else{w=q[3]&65535;h=q[3]>>16;}
 struct mc_card*t=&g->card[c];unsigned uv=q[2]&65535,cl=q[2]>>16,bit=0;int lx=(int16_t)q[1];
 if(cl==0x34f6&&(page&511)==0x6d){
  if(op==0x2c&&uv==0x2801&&ly==50&&w==3&&h==66){if(lx==42)bit=1;else if(lx==215)bit=2;}
  if(op==0x2c&&uv==0x1055&&lx==50&&ly==121&&w==128&&h==3)bit=4;
  if(op==0x64&&uv==0x1058&&lx==178&&ly==121&&w==32&&h==3)bit=8;
 }
 if(bit){if(t->frame&bit)g->failed=1;t->frame|=bit;g->mask|=1u<<c;}
 int used=hp_add(&t->hp,q,n,page,epoch,id)|sg_add(&t->stats,q,n,page);
 if(used){if(t->seen&&t->epoch!=epoch)g->failed=1;t->epoch=epoch;t->seen=1;g->mask|=1u<<c;}
 return used||bit;
}
/* Name must come from a complete, validated native parser line at exact row.
 * chars include spaces; metrics are vetted mixed8. No copies or hardcoded name. */
static int mc_name(struct mc_plan*g,unsigned c,int sx,int sy,const char*s,int source_complete,sg_metric_fn metric,void*ctx){
 if(!source_complete){g->failed=1;return 0;}
 if(c>=3||!s||sy!=50+(int)c*84||sx<250+(int)c*16||sx>420+(int)c*16)return 0;
 struct mc_card*t=&g->card[c];if(t->name){g->failed=1;return 0;}int pen=0,lo=999,hi=0;unsigned i;
 for(i=0;i<24&&s[i];i++){unsigned ch=(unsigned char)s[i];if(ch==' '){pen+=4;continue;}struct sg_metric m;
  if(ch=='%'||!metric(ctx,ch,&m)||m.advance<1||m.advance>24||m.lo<0||m.hi<=m.lo||m.hi>m.advance){g->failed=1;return 0;}
  if(lo==999)lo=pen+m.lo;hi=pen+m.hi;pen+=m.advance;
 }
 if(i==24||lo==999||hi-lo>157){g->failed=1;return 0;}t->name=1;t->name_x=258+16*c-lo;t->name_sx=sx;t->name_text=s;g->mask|=1u<<c;return 1;
}
/* Call only after a fully terminated bounded/cycle-free OT and successful name
 * parser. Small7 metrics for labels/digits. Entire Main stays old on failure. */
static unsigned mc_finish(struct mc_plan*g,int complete,hp_metric_fn hm,sg_metric_fn sm,void*ctx){
 g->ready=0;if(!complete||g->failed||(g->mask!=1&&g->mask!=3&&g->mask!=7))return 0;
 for(unsigned c=0;c<3;c++)if(g->mask&(1u<<c)){struct mc_card*t=&g->card[c];if(t->frame!=15||!t->name||!hp_finish(&t->hp,hm,ctx)||!sg_finish_spacing(&t->stats,sm,ctx,3,6))return 0;}
 return g->ready=g->mask;
}
/* Target offsets are source/card based, never inferred from old transformed Y. */
static int mc_baseline(unsigned c,unsigned role){return (role==0?23:role==1?35:role==2?44:52)+42*c;}
static int mc_name_equal(const char*a,const char*b){if(!a||!b)return 0;for(unsigned i=0;i<24;i++){if(a[i]!=b[i])return 0;if(!a[i])return 1;}return 0;}
/* Exact legacy Main helper_text adapter. Outputs role9 small7 for HP/stats.
 * Names use the original validated parsed-line descriptor (see API), not this
 * one-character matcher. Never use it unless whole mc_finish mask succeeded. */
static int mc_text(const struct mc_plan*g,const char*s,int x,int y,int*nx,int*ny,unsigned*role,unsigned wide){
 if(!g->ready||!s)return 0;
 static const signed char label_shift[6]={0,-1,-7,0,-3,-2};
 for(unsigned c=0;c<3;c++)if(g->ready&(1u<<c)){
  int dx=208+16*c,base=44*c;const struct mc_card*t=&g->card[c];int out;
  if(y==12+base&&x==t->name_sx&&mc_name_equal(s,t->name_text)){*nx=t->name_x;*ny=(wide==2?24:wide?22:23)+42*c;*role=wide?8:10;return 1;}
  if(y==23+base&&hp_text_x(&t->hp,s,x-dx,34,&out)){*nx=dx+out+(wide==2&&hp_equal(s,"INNATE")?40:0);*ny=(wide==2?44:35)+42*c;*role=wide==2?14:wide?11:9;return 1;}
  for(unsigned f=0;f<6;f++){unsigned row=f/3;if(y!=34+base+11*(int)row)continue;
   if(x==dx+sg_lx[f]+label_shift[f]&&sg_equal(s,sg_labels[f])){*nx=dx+t->stats.f[f].label_x;*ny=(wide==2?63+17*(f/2):(wide?43:44)+8*row+42*c);*role=wide==2?14:wide?11:9;return 1;}
   if(!s[0]||s[1])continue;
   for(unsigned j=0;j<t->stats.f[f].count;j++){const struct sg_digit*d=&t->stats.f[f].digit[j];int shift=f%3==1?-4-(d->ch=='1'):0;
    if(x==dx+d->sx+shift&&(unsigned char)s[0]==d->ch){*nx=dx+d->dx;*ny=(wide==2?63+17*(f/2):(wide?43:44)+8*row+42*c);*role=wide==2?14:wide?11:9;return 1;}
   }
  }
 }
 return 0;
}
#endif
