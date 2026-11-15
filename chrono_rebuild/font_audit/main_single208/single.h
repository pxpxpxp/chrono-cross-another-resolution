#ifndef MAIN_SINGLE208_H
#define MAIN_SINGLE208_H
#include "../items_helper192/main_cards.h"
#include "../items_helper192/wide_card.h"
/* Source-only layout transaction. No RAM reads, allocations, glyph bitmaps or
 * production hooks. Caller must prove transformed DRAWENV clip/offset and full
 * bounded graph; a final staging failure discards the WHOLE proposed frame. */
struct ms_plan {unsigned ready,epoch;int lx[6],vx[6],dy[6],dx[6][3];};
struct ms_clip {int left,top,right,bottom,offset_x,offset_y;unsigned proven;};
static void ms_reset(struct ms_plan*p){p->ready=0;}
static int ms_prepare(struct ms_plan*p,const struct mc_plan*c,const struct wc_plan*w,const struct ng_plan*g,const struct ms_clip*clip,int complete,sg_metric_fn metric,void*ctx){
 p->ready=0;if(!complete||!clip||!clip->proven||clip->offset_x||clip->offset_y||clip->left>250||clip->top>21||clip->right<507||clip->bottom<117||!c||!w||!g||c->failed||w->failed||g->failed||c->ready!=1||w->ready!=1||g->ready!=1||c->mask!=1||w->mask[0][0]!=0xffffffffu||w->mask[0][1]!=15u||g->epoch[0]!=w->epoch[0]||c->card[0].epoch!=w->epoch[0])return 0;
 if(g->mask[0]!=0x92&&g->mask[0]!=8191)return 0;
 for(unsigned k=1;k<3;k++)if(w->mask[k][0]||w->mask[k][1]||g->mask[k])return 0;
 const struct mc_card*t=&c->card[0];if(!t->name||t->frame!=15||!t->hp.ready||!t->stats.ready)return 0;
 /* Original source ordering STR ACC MAG / RES AGL M.RES -> two columns. */
 for(unsigned f=0;f<6;f++){
  const struct sg_field*v=&t->stats.f[f];if(v->count<1||v->count>3||v->label_seen!=(1u|(((1u<<v->count)-1)<<1)))return 0;
  int a,lo,hi;if(!sg_measure(metric,ctx,sg_labels[f],&a,&lo,&hi))return 0;int x=258+126*(f&1);p->lx[f]=x-lo;int pen=x+hi-lo+5;p->vx[f]=pen;p->dy[f]=63+17*(f/2);
  for(unsigned j=v->count;j-->0;){struct sg_metric m;if(!metric(ctx,v->digit[j].ch,&m)||m.advance<1||m.advance>24||m.lo<0||m.hi<=m.lo||m.hi>m.advance)return 0;
   if(j==v->count-1)pen-=m.lo;p->dx[f][j]=pen;if(pen+m.hi>x+114)return 0;pen+=m.advance;}
 }
 p->epoch=w->epoch[0];p->ready=1;return 1;
}
/* Inputs are the legacy helper_text call anchors, before mc_text. Only known
 * parsed names/stat fields move. Body uses corrected8 master role14, name9 role8. */
static int ms_text(const struct ms_plan*p,const struct mc_plan*c,const char*s,int x,int y,int*nx,int*ny,unsigned*role){
 if(!p->ready||!c||c->ready!=1||!s)return 0;const struct mc_card*t=&c->card[0];
 if(y==12&&x==t->name_sx&&mc_name_equal(s,t->name_text)){*nx=t->name_x;*ny=24;*role=8;return 1;}
 int hx;if(y==23&&hp_text_x(&t->hp,s,x-208,34,&hx)){*nx=208+hx+(hp_equal(s,"INNATE")?40:0);*ny=44;*role=14;return 1;}
 static const signed char shifts[6]={0,-1,-7,0,-3,-2};
 for(unsigned f=0;f<6;f++){if(y!=34+11*(int)(f/3))continue;
  if(x==208+sg_lx[f]+shifts[f]&&sg_equal(s,sg_labels[f])){*nx=p->lx[f];*ny=p->dy[f];*role=14;return 1;}
  if(!s[0]||s[1])continue;for(unsigned j=0;j<t->stats.f[f].count;j++){const struct sg_digit*d=&t->stats.f[f].digit[j];int sh=f%3==1?-4-(d->ch=='1'):0;if(x==208+d->sx+sh&&(unsigned char)s[0]==d->ch){*nx=p->dx[f][j];*ny=p->dy[f];*role=14;return 1;}}
 }return 0;
}
static unsigned ms_x(unsigned x){return x<258?x:x<378?258+(x-258)*5/3:x+80;}
static unsigned ms_y(unsigned y){return y<=50?y/2:y>=116?112+(y-116)/2:25+(y-50)*87/66;}
/* Ordinary half-height FT4 copied packet, BEFORE wc_move/hp legacy helpers.
 * Native tile UV/color/page untouched. Header-grid frame retains original Y.
 * Return -1 means a registered source has unexpected output: abort transaction. */
static int ms_frame(const struct ms_plan*p,const struct wc_plan*w,uintptr_t id,uint32_t*out,unsigned n){
 if(!p->ready||!w||w->ready!=1||!id||!out)return 0;unsigned i;for(i=0;i<36&&w->id[0][i]!=id;i++);if(i==36)return 0;
 const struct wc_spec*s=&wc_specs[i];unsigned x=s->x,y=s->y/2,b=(s->y+s->h)/2;
 if(n!=9||out[0]>>24!=0x2c||out[2]!=(0x34f60000u|s->uv)||(out[4]>>16&511)!=0x6d||out[1]!=(y<<16|x)||out[3]!=(y<<16|(x+s->w))||out[5]!=(b<<16|x)||out[7]!=(b<<16|(x+s->w)))return -1;
 unsigned left=ms_x(x),right=ms_x(x+s->w),top,bottom;
 if(i==35){top=38;bottom=39;}else if((i>=16&&i<=20)||(i>=27&&i<=34)){top=y;bottom=b;}else{top=ms_y(s->y);bottom=ms_y(s->y+s->h);}
 if(left<250||right>506||top<21||bottom>116||right<=left||bottom<=top)return -1;
 out[1]=top<<16|left;out[3]=top<<16|right;out[5]=bottom<<16|left;out[7]=bottom<<16|right;return 1;
}

static int ms_art(const struct ms_plan*p,const struct mc_plan*c,const struct ng_plan*g,uintptr_t id,uint32_t*out,unsigned n){
 if(!p->ready||!c||!g||c->ready!=1||g->ready!=1||!id||!out)return 0;
 const struct hp_plan*h=&c->card[0].hp;unsigned k;
 for(k=0;k<13&&g->id[0][k]!=id;k++);
 int x,y,w,hh,tx,ty;uint32_t uv,uv1,uv2,uv3;unsigned page;
 if(k<13){unsigned col=k<12?k/3:4,row=k<12?k%3:1;x=381+4*col;y=29+row;w=5;hh=1;tx=x+80;ty=25+2*row;uv=0x36f6b0f0;uv1=0xb0f5;uv2=0xb3f0;uv3=0xb3f5;page=0x0d;}
 else if(id==h->token[2]){x=323;y=35;w=5;hh=6;tx=208+h->slash_x;ty=44;uv=0x34f601d3;uv1=0x1d8;uv2=0xdd3;uv3=0xdd8;page=0x6d;}
 else if(id==h->token[3]){x=412;y=36;w=10;hh=6;tx=248+h->circle_x;ty=45;uv=0x34f614a7;uv1=0x14b1;uv2=0x1fa7;uv3=0x1fb1;page=0x6d;}
 else return 0;
 if(n!=9||out[0]>>24!=0x2c||out[2]!=uv||(out[4]>>16&511)!=page||(out[4]&65535)!=uv1||(out[6]&65535)!=uv2||(out[8]&65535)!=uv3||out[1]!=((unsigned)y<<16|(unsigned)x)||out[3]!=((unsigned)y<<16|(unsigned)(x+w))||out[5]!=((unsigned)(y+hh)<<16|(unsigned)x)||out[7]!=((unsigned)(y+hh)<<16|(unsigned)(x+w)))return -1;
 unsigned height=k<13?3:hh;if(tx<250||tx+w>506||ty<21||ty+(int)height>116)return -1;
 out[1]=(unsigned)ty<<16|tx;out[3]=(unsigned)ty<<16|(tx+w);out[5]=(ty+height)<<16|tx;out[7]=(ty+height)<<16|(tx+w);return 1;
}
#endif
