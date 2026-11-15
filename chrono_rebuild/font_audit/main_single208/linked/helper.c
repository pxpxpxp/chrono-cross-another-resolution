#include "renderer.h"
#include "items_wrap.h"
#include "stat_groups.h"
#include "hp_row.h"
#include "items_group_guard.h"
#define CC_SR_TYPES_ONLY
#include "status_text_runs.h"
#include "main_names.h"
#include "native_grid.h"
#define LM_PER_CALL
#include "lower_main.h"
#include "heading.h"
#include "wide_card.h"
#include "status_frame.h"
#include "status_fields.h"
#include "status_grid.h"
#include "status_text_plan.h"
#include "single.h"
static struct sf_plan*status_frame;
static struct st_plan*status_fields;
static struct stg_plan*status_grid;
struct lower_context{struct ht_plan title;struct lm_plan footer;struct lm_lines lines;int x[6],y[6],left[6];unsigned ready;};
static struct lower_context*lower;
static struct wc_plan*wide;
static struct mc_plan*cards;
static struct ng_plan*grid;
_Static_assert(sizeof(struct cc_sr_context)+sizeof(struct mc_plan)+sizeof(struct ng_plan)<=0x2000,"Main plan exceeds owned tail");
union shared_type {struct ms_plan single;struct items_wrap w;struct {struct sg_plan s;struct hp_plan h;} status;};
struct helper_tail {struct cc_sr_context parsed;struct mc_plan cards;struct ng_plan grid;union shared_type shared;struct lower_context lower;struct wc_plan wide;struct sf_plan status_frame;struct st_plan status_fields;struct stg_plan status_grid;};
_Static_assert(sizeof(uintptr_t)!=4||sizeof(struct helper_tail)<=0x2000,"complete target helper tail exceeds owned arena");
_Static_assert(sizeof(struct helper_tail)<=0x3000,"host test tail exceeds declared arena");
static union shared_type*shared;
#define single shared->single
#define wrap shared->w
static struct sg_field*ms_stat(struct mc_plan*c,unsigned f){return &c->card[0].stats.f[f];}
#define stats shared->status.s
#define status_hp shared->status.h
static unsigned current_mode;
#define CC_ALLOCATE_MODAL (*(uint32_t*)0x801f3308)
int helper_font_y(int x,int y){
 switch(current_mode){
 case 0:
  if(x>=250&&y>=48&&y<300){unsigned card=(unsigned)(y-48)/84;return 12+11*(4*card+((y-48-84*card)>>4));}break;
 case 1:
  if(x<240&&y>=48&&y<=130)return 23+11*((y-48)/16);break;
 case 2:
  if(x>=250){if(y>=350)return 179+11*((y-358)/18);if(y==340)return 168;}
  if(x<240&&y>=32&&y<400){int card=(y-32)/132;return 18+11*(6*card+(y-32-132*card)/16);}break;
 case 3:
  if(x>=250&&y>=340)return 168+11*((y-340)>>4);
  if(x<240){if(y>=300)return 166+((y-300)*2)/5;if(y>=180)return (y>>1)+16;if(y>=69){int base=33;if(y>=137){y-=68;base=77;}return base+11*((y-69)/16);}if(y>=48)return 22;}break;
 case 6:
  if(x>=93&&x<=165&&(unsigned)(y-228)<=1)return 109;
  if(x>=500&&x<=540&&y==258)return 135;
  static const struct {unsigned short y;unsigned char x,out;} fixed[]={{246,156,121},{268,156,132},{286,156,143},{350,18,177},{368,18,188},{350,146,181},{368,146,195}};for(unsigned i=0;i<7;i++)if(x==128+fixed[i].x&&y==fixed[i].y)return fixed[i].out;break;
 case 7:
  if(x>=250){if(y>=344){int row=(y-344)/18;return 169+10*row+(CC_ALLOCATE_MODAL==4?0:5+row);}if(y==47)return 24;if(y==71)return 37;}break;
 }
 return y>>1;
}
static unsigned active,done;
static struct cc_sr_context*runs;
static unsigned advance(unsigned c){unsigned k=encode(c);return k?((const unsigned char*)0x80072580)[k-32]:0;}

static int metric(void*unused,unsigned ch,struct sg_metric*m){(void)unused;unsigned k=encode(ch);if(!k)return 0;const uint16_t*g=(const uint16_t*)(0x800567d0+22*(k-32));int lo=1000,hi=-1;
 for(unsigned y=0;y<11;y++){unsigned x=0;while(x<11){if(!(g[y]&(0x8000>>x))){x++;continue;}unsigned first=x;while(x<11&&(g[y]&(0x8000>>x)))x++;int l=current_mode?first*3/2:first*9/8,r=l+(current_mode?((x-first)*3+1)/2:((x-first)*9+4)/8);if(l<lo)lo=l;if(r>hi)hi=r;}}
 *m=(struct sg_metric){current_mode?((const unsigned char*)0x80072580)[k-32]*3/2:(((const unsigned char*)0x80072580)[k-32]*9+4)/8,lo,hi};return hi>lo;
}
static int hp_metric(void*v,unsigned c,struct hp_metric*m){struct sg_metric z;if(!metric(v,c,&z))return 0;*m=(struct hp_metric){z.advance,z.lo,z.hi};return 1;}
static __attribute__((noinline,minsize)) int prepare_stats(const uint32_t*head){unsigned page=0,epoch=0,matched_epoch=0,seen=0;
 for(unsigned hops=0;hops<4096;hops++){
  uintptr_t a=(uintptr_t)head;if(a<0x80000000||a>0x801ffffc||(a&3))return 0;uint32_t tag=*head,n=tag>>24;if(n>(0x80200000u-a-4)/4)return 0;const uint32_t*p=head+1;
  if(n){unsigned op=p[0]>>24;if(op==0xe1)page=p[0]&511;if(op==0xe3||op==0xe4||op==0xe5||op==0xe6)epoch++;
   if(n>=9&&(op==0x2c||op==0x2e))page=p[4]>>16;
   if(!current_mode){wc_add(wide,p,n,page,epoch,(uintptr_t)p);ht_add(&lower->title,p,n,page,epoch);lm_add(&lower->footer,p,n,page,epoch,(uintptr_t)p);lm_line_add(&lower->lines,p,n,page,(uintptr_t)p);ng_add(grid,p,n,page,epoch,(uintptr_t)p);mc_add(cards,p,n,page,epoch,(uintptr_t)p);}else{stg_add(status_grid,p,n,page,epoch,(uintptr_t)p);sf_add(status_frame,p,n,page,epoch,(uintptr_t)p);st_add(status_fields,p,n,page,epoch,(uintptr_t)p);hp_add(&status_hp,p,n,page,epoch,(uintptr_t)p);
   if(sg_add(&stats,p,n,page)){if(seen&&matched_epoch!=epoch)return 0;seen=1;matched_epoch=epoch;}}}
  if(tag&0x800000){if(current_mode){sg_finish(&stats,metric,0);hp_finish(&status_hp,hp_metric,0);}return 1;}if(tag&3)return 0;head=(const uint32_t*)(0x80000000u|(tag&0xffffff));
 }
 return 0;
}
/* Narrow first prototype: naturally acquired Bone only. Other data retains
 * historical135 rendering rather than guessing paragraph/layout semantics. */
static int lower_metric(void*v,unsigned c,struct lm_metric*m){unsigned k=encode(c);if(!k)return 0;unsigned a=advance(c);m->advance=(a*8+2)/5;m->lo=m->top=99;m->hi=m->bottom=0;if(c==' '){m->lo=m->top=0;return 1;}const uint16_t*g=(const uint16_t*)(0x800567d0+22*(k-32));for(unsigned y=0;y<(current_mode==1?10u:11u);y++){unsigned bits=current_mode==1?hr_eight_row(g,c,y):g[y],x=0;while(x<11){if(!(bits&(0x8000>>x))){x++;continue;}unsigned first=x;while(x<11&&(bits&(0x8000>>x)))x++;int l=first*8/5,r=l+((x-first)*8+2)/5;if(l<m->lo)m->lo=l;if(r>m->hi)m->hi=r;if((int)y<m->top)m->top=y;if((int)y+1>m->bottom)m->bottom=y+1;}}return m->hi>m->lo;}
static unsigned title_advance(void*v,unsigned c){(void)v;unsigned a=advance(c);return a?(a*8+2)/5:0;}
static int wide_metric(void*v,unsigned c,struct sg_metric*m){struct lm_metric a;if(!lower_metric(v,c,&a))return 0;*m=(struct sg_metric){a.advance,a.lo,a.hi};return 1;}
static int wide_hp_metric(void*v,unsigned c,struct hp_metric*m){struct sg_metric a;if(!wide_metric(v,c,&a))return 0;*m=(struct hp_metric){a.advance,a.lo,a.hi};return 1;}
static int fixed_metric(void*v,unsigned c,struct st_metric*m){struct sg_metric a;if(!wide_metric(v,c,&a))return 0;*m=(struct st_metric){a.advance,a.lo,a.hi};return 1;}
/* Called only after the original whole-card plan already validated all source
 * descriptors. Re-measuring may change derived coordinates, never source IDs. */
#undef stats
static unsigned card_remeasure(unsigned w){
 unsigned mask=cards->mask;cards->failed=0;cards->ready=0;
 for(unsigned c=0;c<3;c++)if(mask&(1u<<c)){struct mc_card*t=&cards->card[c];const char*s=t->name_text;int sx=t->name_sx;t->name=0;if(!mc_name(cards,c,sx,50+84*c,s,1,w?wide_metric:metric,0))return 0;}
 if(!w)return mc_finish(cards,1,hp_metric,metric,0);
 for(unsigned c=0;c<3;c++)if(mask&(1u<<c)){struct mc_card*t=&cards->card[c];if(t->frame!=15||!t->name||!hp_finish_bounded(&t->hp,wide_hp_metric,0,246)||!sg_finish_bounded(&t->stats,wide_metric,0,3,5,209))return 0;}
 return cards->ready=mask;
}
#define stats shared->status.s
unsigned helper_prepare(unsigned mode,const uint32_t*head,struct cc_sr_context*c,unsigned profile_ok){
 unsigned traversed=0;active=done=0;runs=c;current_mode=mode;struct helper_tail*tail=(struct helper_tail*)c;cards=&tail->cards;grid=&tail->grid;shared=&tail->shared;lower=&tail->lower;wide=&tail->wide;status_frame=&tail->status_frame;status_fields=&tail->status_fields;status_grid=&tail->status_grid;stg_reset(status_grid);sf_reset(status_frame);st_reset(status_fields);wc_reset(wide);lower->ready=0;ht_reset(&lower->title);lm_reset(&lower->footer);lower->lines.failed=lower->lines.mask=0;
 if(!mode){ms_reset(&single);ng_reset(grid);mc_reset(cards);if(profile_ok&&prepare_stats(head)&&mc_names(cards,c,metric,0)){unsigned ready=mc_finish(cards,1,hp_metric,metric,0);if(ng_finish(grid,ready,1)){if(wc_finish(wide,ready,grid->ready,1)&&!card_remeasure(1)){wide->ready=0;if(!card_remeasure(0)){cards->ready=0;return 0;}}if(!*(volatile unsigned*)0x801f4110&&!lower->lines.failed&&lower->lines.mask==63&&lm_finish(&lower->footer,1,lower_metric,0)){unsigned i;for(i=0;i<6;i++)if(!lm_menu(i,lower_metric,0,&lower->x[i],&lower->y[i],&lower->left[i]))break;lower->ready=i==6;}/* Bit1 is RESERVED proof from caller: full inherited draw clip and offset,
 never inferred from profile scan. Not supplied by current production caller. */
 if(profile_ok&2){const struct ms_clip clip={250,21,507,117,0,0,1};if(ms_prepare(&single,cards,wide,grid,&clip,1,wide_metric,0))for(unsigned f=0;f<6;f++){(*ms_stat(cards,f)).label_x=single.lx[f]-208;for(unsigned j=0;j<(*ms_stat(cards,f)).count;j++)(*ms_stat(cards,f)).digit[j].dx=single.dx[f][j]-208;}}
 return (single.ready?32:0)|ready|(lower->ready?8:0)|(ht_finish(&lower->title,1,title_advance,0)?16:0);}cards->ready=0;}return 0;}if(mode==1){sg_reset(&stats);hp_reset(&status_hp);traversed=prepare_stats(head);}else wrap.rows=0;
 if(mode==1){if(traversed&&profile_ok&&sb_text_ready(c,wide_metric,0)&&sf_finish(status_frame,mode,1)&&st_finish(status_fields,mode,1,fixed_metric,0)&&status_fields->profile_end==92&&sg_finish_bounded(&stats,wide_metric,0,3,5,188)&&hp_finish_bounded(&status_hp,wide_hp_metric,0,224)){stg_finish(status_grid,mode,traversed,status_frame->ready);active=4;return 0;}status_frame->ready=status_fields->ready=0;sg_finish(&stats,metric,0);hp_finish(&status_hp,hp_metric,0);}
 if((mode==1||mode==3)&&profile_ok){unsigned found=0;
  for(unsigned i=0;i<c->lines;i++){struct cc_sr_line*l=&c->line[i];
   if(mode==1?(l->x>=240||(l->y<190&&l->y!=50)):(l->x<250||l->y<340))continue;
   unsigned width=0;for(unsigned j=0;j<l->length;j++){unsigned a=advance((unsigned char)l->text[j]);if(!a||a>11)return 0;width+=a*3/2;}
   if(mode==1?width>165:width>225)return 0;found++;}
  if(found)active=mode==1?2:3;return 0;
 }
 if(mode!=4||!profile_ok||*(uint32_t*)0x800712d8!=0x100||*(uint32_t*)0x800712dc)return 0;
 unsigned n=0,found=0,rgb=0;
 for(unsigned i=0;i<c->lines;i++){
  struct cc_sr_line*l=&c->line[i];
  if(l->x<240){unsigned sum=0;for(unsigned j=0;j<l->length;j++){unsigned a=advance((unsigned char)l->text[j]);if(!a||a>11)return 0;sum+=(a*8+2)/5;}if(l->x+sum>230)return 0;continue;}
  if(l->x!=246||l->y!=334+24*found||found==3||(found&&l->rgb!=rgb))return 0;rgb=l->rgb;
  if(found){if(n+1>=IW_INPUT)return 0;wrap.joined[n++]=' ';}
  for(unsigned j=0;j<l->length;j++){if(n+1>=IW_INPUT)return 0;wrap.joined[n++]=l->text[j];}found++;
 }
 if(found!=3)return 0;wrap.joined[n]=0;if(!iw_wrap(&wrap,advance,239))return 0;
 struct iw_group g={0};
 for(unsigned hops=0;hops<4096;hops++){
  uintptr_t a=(uintptr_t)head;if(a<0x80000000||a>0x801ffffc||(a&3))return 0;
  uint32_t tag=*head;unsigned count=tag>>24;if(count>(0x80200000u-a-4)/4)return 0;
  if(count){const uint32_t*p=head+1;unsigned op=p[0]>>24;int desc=0;
   if(count>=4&&(op==0x64||op==0x66||op==0x2c||op==0x2e)&&p[2]>>16==0x2c20){int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);desc=x>=246&&x<=494&&y>=334&&y<=394;}
   iw_group_add(&g,desc);
  }
  if(tag&0x800000){active=iw_group_ok(&g);return 0;}
  if(tag&3)return 0;head=(const uint32_t*)(0x80000000u|(tag&0xffffff));
 }
 return 0;
}
#include "menu_labels.h"
int helper_text(struct hr_context*c,const char*s,int x,int y,unsigned rgb,unsigned scale,unsigned ratio){
 if(active==4&&scale==1){int nx=x,ny=y;if(st_place(status_fields,s,x,y,&nx,&ny))return hr_text(c,s,nx,ny,rgb,1,14);if(hp_text_x(&status_hp,s,x,y,&nx))return hr_text(c,s,nx-22,y,rgb,1,14);if(sg_place(&stats,s,x,y,wide_metric,0,&nx))return hr_text(c,s,nx-22,y-1,rgb,1,14);for(unsigned i=0;i<runs->lines;i++)if(s==runs->line[i].text)return hr_text(c,s,26,runs->line[i].y==50?22:y-2,rgb,1,14);}
 if(!current_mode&&lower->ready&&scale==1&&lm_place(&lower->footer,s,x,y,&x,&y))return hr_text(c,s,x,y,rgb,1,8);

 if(!current_mode&&cards->ready&&scale==1){if(mc_text(cards,s,x,y,&x,&y,&ratio,single.ready?2:wide->ready))return hr_text(c,s,x,y,rgb,scale,ratio);if(ht_place(&lower->title,s,x,y,&x,&y))return hr_text(c,s,x,y,rgb,1,8);if(x>=250&&y>=148&&y<=203&&(y-148)%11==0){unsigned row=(y-148)/11;y=152+10*row;if(ml169_match(*(volatile unsigned*)0x801f4110,cards->ready,s,x,row)){if(lower->ready){x=lower->x[row];y=lower->y[row];ratio=8;}else{y-=4;ratio=10;}}}}
 if(scale==1){const char*t=0;
  if(current_mode==1){if(x==381&&y==12)t="Member's Condition";else if(x==69&&y==67)t="STAMINA RECOVERY";}
  if(t){unsigned i=0,w=0;for(;i<24;i++){if(s[i]!=t[i])break;if(!t[i]){if(w<=200){if(y==67)ratio=9;else{x=496-w;ratio=14;}}break;}unsigned a=advance((unsigned char)s[i]);if(!a||a>11)break;w+=y==67?(a*9+4)/8:(a*8+2)/5;}}
 }
 if(current_mode==1&&scale==1&&hp_text_x(&status_hp,s,x,y,&x))ratio=3;
 if(current_mode==1&&scale==1&&sg_place(&stats,s,x,y,metric,0,&x))ratio=3;
 if((active==2||active==3)&&scale==1){
  for(unsigned i=0;i<runs->lines;i++){struct cc_sr_line*l=&runs->line[i];
   if(s==l->text&&(active==2?(l->x<240&&(l->y>=190||l->y==50)):(l->x>=250&&l->y>=340))){ratio=3;x=active==2?48:259;break;}}
 }
 if(active==1){
  if(x==246&&(y==167||y==179||y==191)){
   int known=0;for(unsigned i=0;i<runs->lines;i++)if(s==runs->line[i].text&&runs->line[i].x==246)known=1;
   if(known){if(done)return 1;done=1;for(unsigned j=0;j<wrap.rows;j++)if(!hr_text(c,wrap.line[j],246,153+12*j,rgb,1,8))return 0;return 1;}
  }
  ratio=8;
 }
 return hr_text(c,s,x,y,rgb,scale,ratio);
}
/* Operates only on copied packet; originals never mutated. Exact native frame
 * metadata and vertex range scope the enlarged description frame. */
int helper_border(const uint32_t*in,uint32_t*out,unsigned n){
 if(!current_mode&&single.ready){int a=wc_move(wide,(uintptr_t)in,out,n,1);if(a<0)return 0;int b=ms_art(&single,cards,grid,(uintptr_t)in,out,n);if(b<0)return 0;}
 else if(!current_mode&&wide->ready){wc_move(wide,(uintptr_t)in,out,n,0);wc_grid_move(wide,grid,(uintptr_t)in,out,n);}
 if(!current_mode&&lower->ready){for(unsigned row=0;row<6;row++)lm_line_move(&lower->lines,(uintptr_t)in,out,n,row,lower->left[row]);
 if((uintptr_t)in==lower->footer.fixed_id[10]&&n==9&&(out[0]>>24)==0x2c&&out[2]==0x34f60054&&(out[4]>>16&511)==0x6d&&out[1]==(195u<<16|30)&&out[3]==(195u<<16|44)&&out[5]==(201u<<16|30)&&out[7]==(201u<<16|44))for(unsigned i=1;i<=7;i+=2)out[i]+=2u<<16;}

 if(!current_mode&&!single.ready&&cards->ready&&n==9){for(unsigned k=0;k<3;k++)if(cards->ready&(1u<<k)){struct hp_plan*h=&cards->card[k].hp;int x;if((uintptr_t)in==h->token[2])x=h->slash_x;else if((uintptr_t)in==h->token[3])x=h->circle_x;else continue;int dx=x+208+16*k-(int16_t)out[1];for(unsigned j=1;j<=7;j+=2)out[j]=(out[j]&0xffff0000u)|(uint16_t)((int16_t)out[j]+dx);}}
 if(current_mode==1){if(active==4){stg_move(status_grid,(uintptr_t)in,out,n);sf_move(status_frame,(uintptr_t)in,out,n);if(hp_move_copy(&status_hp,(uintptr_t)in,out,n))for(unsigned j=1;j<=7;j+=2)out[j]=(out[j]&0xffff0000u)|(uint16_t)((int16_t)out[j]-22);}else hp_move_copy(&status_hp,(uintptr_t)in,out,9);}
 if(active!=1||n!=9||in[0]>>24!=0x2c||in[2]>>16!=0x34f6||(in[4]>>16&511)!=0x6d)return 1;
 for(unsigned i=0;i<4;i++){int x=(int16_t)in[1+2*i],y=(int16_t)(in[1+2*i]>>16);if(x<238||x>494||y<318||y>406)return 1;}
 for(unsigned i=0;i<4;i++)if((int16_t)(in[1+2*i]>>16)<=338)out[1+2*i]-=11u<<16;
return 1;
}
#ifndef CC_HOST_TEST
__asm__(".section .text.entry,\"ax\",@progbits\n.set noreorder\n.globl helper_entry\nhelper_entry:\nj helper_text\nnop\nj helper_prepare\nnop\nj helper_border\nnop\nj helper_font_y\nnop\n");

#endif
