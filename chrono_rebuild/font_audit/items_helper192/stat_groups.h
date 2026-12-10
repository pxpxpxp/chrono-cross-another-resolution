#ifndef CC_STATUS_GROUPS_H
#define CC_STATUS_GROUPS_H
#include <stdint.h>
/* No RAM reads, allocations or game bytes. Caller supplies already bounded,
 * original packet words/current page and authentic glyph ink metrics.
 * Intended only for Status mode1. Not Equip/Main/HP/stamina. */
#define SG_FIELDS 6
#define SG_DIGITS 3
struct sg_digit {int16_t sx;unsigned char ch,slot;int16_t dx;};
struct sg_field {unsigned char label_seen,count;struct sg_digit digit[SG_DIGITS];int label_x,value_x;};
struct sg_plan {unsigned failed,ready;struct sg_field f[SG_FIELDS];};
struct sg_metric {int advance,lo,hi;}; /* hi exclusive; nonempty glyph ink */
typedef int (*sg_metric_fn)(void*,unsigned,struct sg_metric*);
static const char*const sg_labels[6]={"STR.","ACC.","MAG.","RES.","AGL.","M.RES."};
static const uint16_t sg_uv[6]={0x7301,0x733c,0x7376,0x731f,0x735b,0x7397};
static const unsigned char sg_lx[6]={50,103,161,50,105,156};
static const unsigned char sg_lw[6]={26,28,29,26,23,39};
static const unsigned char sg_right[6]={90,146,202,90,146,202};
static const uint16_t sg_num[10]={0x1406,0x140e,0x1416,0x141f,0x1427,0x142f,0x1438,0x1440,0x1448,0x1450};
static int sg_y(unsigned f){return f<3?89:105;}
static void sg_reset(struct sg_plan*p){p->failed=p->ready=0;for(unsigned f=0;f<6;f++){p->f[f].label_seen=0;p->f[f].count=0;}}
static int sg_equal(const char*a,const char*b){for(unsigned i=0;i<8;i++){if(a[i]!=b[i])return 0;if(!a[i])return 1;}return 0;}
/* Return1 when packet belongs to guarded source region,0 otherwise.
 * Any unrecognized drawable in stat rows fails the whole plan conservatively.
 * Page is the current original texture page, including E1 for sprites.
 * n MUST be bounded by the caller before this function reads p[0..n). */
static __attribute__((noinline,minsize)) int sg_add(struct sg_plan*g,const uint32_t*p,unsigned n,unsigned page){
 if(!n)return 0;unsigned op=p[0]>>24;
 if(n<2)return 0;
 int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);
 if((y!=89&&y!=105)||x<48||x>210)return 0;
 if(op!=0x64&&op!=0x2c){g->failed=1;return 1;}
 if(n!=(op==0x64?4u:9u)){g->failed=1;return 1;}
 unsigned row=y==89?0:3;unsigned uv=p[2]&65535,cl=p[2]>>16;
 int w=op==0x64?(p[3]&65535):(int16_t)p[3]-x;
 int h=op==0x64?(p[3]>>16):(int16_t)(p[5]>>16)-y;
 if(op==0x2c)page=p[4]>>16;
 for(unsigned f=row;f<row+3;f++)if(x==sg_lx[f]&&uv==sg_uv[f]){
  if(cl!=0x1832||(page&511)!=0x6c||w!=sg_lw[f]||h!=10||(g->f[f].label_seen&1)){g->failed=1;return 1;}
  g->f[f].label_seen|=1;return 1;
 }
 unsigned d;for(d=0;d<10&&sg_num[d]!=uv;d++);
 if(d==10||cl!=0x34f6||(page&511)!=0x6d||h!=10||w!=(d==1?6:(d==0||d==6?7:8))){g->failed=1;return 1;}
 int base=x-(d==1);unsigned f=row+(base<=90?0:base<=146?1:2);
 if(base<sg_right[f]-16||base>sg_right[f]||((sg_right[f]-base)&7)){g->failed=1;return 1;}
 struct sg_field*t=&g->f[f];unsigned slot=(sg_right[f]-base)/8;
 if(t->count==3){g->failed=1;return 1;}
 if(t->label_seen&(2u<<slot)){g->failed=1;return 1;}
 t->label_seen|=2u<<slot;t->count++;
 t->digit[slot]=(struct sg_digit){(int16_t)x,(unsigned char)('0'+d),(unsigned char)slot,0};return 1;
}
static int sg_measure(sg_metric_fn metric,void*ctx,const char*s,int*advance,int*lo,int*hi){
 int pen=0,l=10000,r=-1;
 for(unsigned i=0;s[i];i++){
  if(i>=15)return 0;struct sg_metric m;
  if(!metric(ctx,(unsigned char)s[i],&m)||m.advance<=0||m.advance>24||m.lo<0||m.hi<=m.lo||m.hi>m.advance)return 0;
  if(!i)l=m.lo;r=pen+m.hi;pen+=m.advance;
 }if(r<0)return 0;*advance=pen;*lo=l;*hi=r;return 1;
}
static int sg_finish_bounded(struct sg_plan*g,sg_metric_fn metric,void*ctx,int labelgap,int groupgap,int maxwidth){
 g->ready=0;if(g->failed||(maxwidth!=165&&maxwidth!=188&&maxwidth!=209))return 0;int col[3]={0};
 for(unsigned f=0;f<6;f++){
  struct sg_field*t=&g->f[f];if(!t->count||t->count>3||t->label_seen!=(1u|(((1u<<t->count)-1)<<1)))return 0;
  int a,h,l;if(!sg_measure(metric,ctx,sg_labels[f],&a,&l,&h))return 0;int lw=h-l;t->label_x=-l;
  int pen=0,low=10000,high=-1;
  for(unsigned j=t->count;j-->0;){struct sg_metric m;
   if(!metric(ctx,t->digit[j].ch,&m)||m.advance<=0||m.advance>24||m.lo<0||m.hi<=m.lo||m.hi>m.advance)return 0;
   t->digit[j].dx=pen;if(!pen)low=m.lo;high=pen+m.hi;pen+=m.advance;
  }
  /* Temporarily keep the negative right ink edge. The two rows share
   * a column boundary even when their labels or values differ in width. */
  t->value_x=-high;
  unsigned c=f<3?f:f-3;int width=lw+labelgap+high-low;if(width>col[c])col[c]=width;
 }
 if(col[0]+col[1]+col[2]+2*groupgap>maxwidth)return 0;
 int left=48;
 for(unsigned c=0;c<3;c++){
  int right=left+col[c];
  for(unsigned f=c;f<SG_FIELDS;f+=3){
   struct sg_field*t=&g->f[f];
   t->label_x+=left;
   t->value_x+=right;
   for(unsigned j=0;j<t->count;j++)t->digit[j].dx+=t->value_x;
  }
  left=right+groupgap;
 }
 g->ready=1;return 1;
}
static int sg_finish_spacing(struct sg_plan*g,sg_metric_fn metric,void*ctx,int labelgap,int groupgap){return sg_finish_bounded(g,metric,ctx,labelgap,groupgap,165);}
static int sg_finish(struct sg_plan*g,sg_metric_fn metric,void*ctx){return sg_finish_spacing(g,metric,ctx,1,4);}
/* Pure, order-independent placement: no source call suppression or batching.
 * Match whole staticlabel by content/source anchor, digits by char/sourceXY.
 * Caller retains color, baseline and 3/2 glyph rendering. Unmatched calls stay
 * historical. Rendering must not mix a failed plan's placements. */
static int sg_place(const struct sg_plan*g,const char*s,int sx,int y,sg_metric_fn metric,void*ctx,int*outx){
 if(!g->ready||!s)return 0;unsigned row;if(y==45)row=0;else if(y==56)row=3;else return 0;
 for(unsigned f=row;f<row+3;f++){
  if(sx==sg_lx[f]&&sg_equal(s,sg_labels[f])){*outx=g->f[f].label_x;return 1;}
  if(!s[0]||s[1])continue;
  for(unsigned j=0;j<g->f[f].count;j++){
   struct sg_digit d=g->f[f].digit[j];
   if(sx==d.sx&&(unsigned char)s[0]==d.ch){*outx=d.dx;return 1;}
  }
 }return 0;
}
#endif
