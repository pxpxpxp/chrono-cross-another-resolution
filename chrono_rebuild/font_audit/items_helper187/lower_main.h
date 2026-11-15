#ifndef LOWER_MAIN170_H
#define LOWER_MAIN170_H
#include <stdint.h>
struct lm_metric{int advance,lo,hi,top,bottom;};
typedef int(*lm_metrics)(void*,unsigned,struct lm_metric*);
struct lm_plan{unsigned failed,ready,seen,epoch,closed,last,rgbmask,rgb[3],clock,coins,star[2],fixed;char clock_ch[7],coin_ch[9],star_ch[2][2];uintptr_t clock_id[7],coin_id[9],star_id[2][2],fixed_id[11];char time[16],gold[11],stars[6];int time_x,gold_x,star_x;int16_t time_pos[15],gold_pos[11],star_pos[6];unsigned gold_len,star_len[2];};
static const uint16_t lm_small[]={0x1406,0x140e,0x1416,0x141f,0x1427,0x142f,0x1438,0x1440,0x1448,0x1450};
static const uint16_t lm_large[]={0x172,0x17c,0x185,0x190,0x198,0x1a3,0x1ad,0x1b7,0x1c1,0x1ca};
static const unsigned char lm_dw[]={9,7,9,8,10,9,9,9,9,9};
static void lm_reset(struct lm_plan*g){g->failed=g->ready=g->seen=g->closed=g->last=g->rgbmask=g->clock=g->coins=g->star[0]=g->star[1]=g->fixed=0;}
static void lm_color(struct lm_plan*g,unsigned group,unsigned rgb){if(g->last!=group+1){if(g->closed&(1u<<group))g->failed=1;if(g->last)g->closed|=1u<<(g->last-1);g->last=group+1;}if((g->rgbmask&(1u<<group))&&g->rgb[group]!=rgb)g->failed=1;g->rgbmask|=1u<<group;g->rgb[group]=rgb;}
static int lm_other(struct lm_plan*g,const uint32_t*p,unsigned n){if(p&&n&&(p[0]>>24)>=0x20&&(p[0]>>24)<0x80&&g->last){g->closed|=1u<<(g->last-1);g->last=0;}return 0;}
/* Original bounded commands; only source footerfont CLUT34f6/page6d.
 * Exact registeredtext/icons mandatory, unrelatedbackgroundpalettes ignored. */
static int lm_add(struct lm_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(!p||n<3||(p[2]>>16)!=0x34f6)return lm_other(g,p,n);int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);
 if(x<30||x>223||y<382||y>410)return lm_other(g,p,n);
 if(g->seen&&g->epoch!=epoch){g->failed=1;return 1;}g->seen=1;g->epoch=epoch;
 unsigned op=p[0]>>24;if(!id||(op!=0x64&&op!=0x2c)||n!=(op==0x64?4u:9u)){g->failed=1;return 1;}
 int w=op==0x64?p[3]&65535:(int16_t)p[3]-x,h=op==0x64?p[3]>>16:(int16_t)(p[5]>>16)-y;
 if(op==0x2c){page=p[4]>>16;if((int16_t)(p[3]>>16)!=y||(int16_t)p[5]!=x||(int16_t)p[7]!=x+w||(int16_t)(p[7]>>16)!=y+h){g->failed=1;return 1;}}
 if((page&511)!=0x6d){g->failed=1;return 1;}unsigned uv=p[2]&65535;
 static const struct{uint16_t uv;unsigned char x,yoff,w,h;}fixed[]={
 {0x2f78,107,0,10,10},{0x3d1e,118,0,3,10},{0x3f35,122,2,13,8},{0x31ec,135,2,10,8},
 {0x289d,173,2,4,3},{0x289d,173,7,4,3},{0x289d,197,2,4,3},{0x289d,197,7,4,3},
 {0x148b,213,18,10,10},{0x1d3,68,10,5,12},{0x54,30,8,14,13}};
 for(unsigned i=0;i<11;i++)if(uv==fixed[i].uv&&x==fixed[i].x&&y==382+fixed[i].yoff&&w==fixed[i].w&&h==fixed[i].h){if(g->fixed&(1u<<i))g->failed=1;g->fixed|=1u<<i;g->fixed_id[i]=id;if(i<10)lm_color(g,i<8?0:i==8?2:1,p[0]&0xffffff);return 1;}
 for(unsigned d=0;d<10;d++){
  if(uv==lm_small[d]&&h==10&&w==(d==1?6:(d==0||d==6?7:8))){int xx=x-(d==1);
   if(y==382){static const unsigned char pos[]={148,156,164,180,188,204,212};for(unsigned i=0;i<7;i++)if(xx==pos[i]){if(g->clock&(1u<<i))g->failed=1;g->clock|=1u<<i;g->clock_ch[i]='0'+d;g->clock_id[i]=id;lm_color(g,0,p[0]&0xffffff);return 1;}}
   if(y==400&&xx<=204&&xx>=140&&!((204-xx)&7)){unsigned i=(204-xx)/8;if(g->coins&(1u<<i))g->failed=1;g->coins|=1u<<i;g->coin_ch[i]='0'+d;g->coin_id[i]=id;lm_color(g,2,p[0]&0xffffff);return 1;}
  }
  if(uv==lm_large[d]&&h==12&&w==lm_dw[d]&&y==392){int xx=x-(d==1);for(unsigned f=0;f<2;f++){int delta=(f?90:56)-xx;if(delta==0||delta==12){unsigned i=delta/12;if(g->star[f]&(1u<<i))g->failed=1;g->star[f]|=1u<<i;g->star_ch[f][i]='0'+d;g->star_id[f][i]=id;lm_color(g,1,p[0]&0xffffff);return 1;}}}
 }
 g->failed=1;return 1;
}
static int lm_word(lm_metrics fn,void*v,const char*s,int*lo,int*hi,int*top,int*bottom){int pen=0;*lo=999;*hi=0;*top=99;*bottom=0;for(unsigned i=0;i<24&&s[i];i++){struct lm_metric m;if(!fn(v,(unsigned char)s[i],&m)||m.advance<1||m.advance>24||m.lo<0||m.hi>m.advance||m.hi<m.lo)return 0;if(m.hi>m.lo){if(pen+m.lo<*lo)*lo=pen+m.lo;*hi=pen+m.hi;if(m.top<*top)*top=m.top;if(m.bottom>*bottom)*bottom=m.bottom;}pen+=m.advance;if(i==23)return 0;}return *hi>*lo;}
static int lm_positions(lm_metrics fn,void*v,const char*s,int x,int16_t*out,unsigned cap){for(unsigned i=0;i<cap;i++){out[i]=x;if(!s[i])return 1;struct lm_metric m;if(!fn(v,(unsigned char)s[i],&m)||m.advance<1||m.advance>24)return 0;x+=m.advance;}return 0;}
static int lm_finish_bounded(struct lm_plan*g,int complete,lm_metrics fn,void*v,int width){g->ready=0;if(!complete||g->failed||g->fixed!=2047||g->clock!=127||!g->coins||g->coins>511||(g->coins&(g->coins+1)))return 0;for(unsigned f=0;f<2;f++)if(g->star[f]!=1&&g->star[f]!=3)return 0;
 unsigned n=0;const char*prefix="Time ";for(unsigned i=0;i<5;i++)g->time[n++]=prefix[i];for(unsigned i=0;i<7;i++){if(i==3||i==5)g->time[n++]=':';g->time[n++]=g->clock_ch[i];}g->time[n]=0;
 n=0;for(int i=8;i>=0;i--)if(g->coins&(1u<<i))g->gold[n++]=g->coin_ch[i];g->gold_len=n;g->gold[n++]='G';g->gold[n]=0;
 n=0;for(unsigned f=0;f<2;f++){g->star_len[f]=g->star[f]==3?2:1;if(f)g->stars[n++]='/';for(int i=1;i>=0;i--)if(g->star[f]&(1u<<i))g->stars[n++]=g->star_ch[f][i];}g->stars[n]=0;
 int lo,hi,t,b;if(!lm_word(fn,v,g->time,&lo,&hi,&t,&b)||hi-lo>width||b>11)return 0;g->time_x=30-lo;
 if(!lm_word(fn,v,g->stars,&lo,&hi,&t,&b)||b>11)return 0;g->star_x=46-lo;int star_end=g->star_x+hi;
 if(!lm_word(fn,v,g->gold,&lo,&hi,&t,&b)||b>11)return 0;g->gold_x=211-hi;if(g->gold_x+lo<star_end+8)return 0;
 
#ifdef LM_PER_CALL
 if(!lm_positions(fn,v,g->time,g->time_x,g->time_pos,15)||!lm_positions(fn,v,g->gold,g->gold_x,g->gold_pos,11)||!lm_positions(fn,v,g->stars,g->star_x,g->star_pos,6))return 0;
#endif
 g->ready=1;return 1;
}
static int lm_finish(struct lm_plan*g,int complete,lm_metrics fn,void*v){return lm_finish_bounded(g,complete,fn,v,193);}
static int lm_menu(unsigned row,lm_metrics fn,void*v,int*x,int*y,int*underline_left){static const char*const word[]={"Status","Elements","Equip.","Items","Customize","Save/Load"};static const unsigned short right[]={385,373,360,348,335,323},left[]={301,292,283,274,265,257};if(row>=6)return 0;int lo,hi,t,b;if(!lm_word(fn,v,word[row],&lo,&hi,&t,&b))return 0;*x=303-9*row;if(*x+hi>right[row]-2)*x=right[row]-2-hi;*y=147+10*row;*underline_left=left[row];if(*x+lo-2<*underline_left)*underline_left=*x+lo-2;return *x+lo>=225&&*y+b<=158+10*(int)row&&*underline_left>=223;}
/* Whole-field callback classification. Native star artwork token is NEVER
 * consumed. Parent tracks emittedmask perprepare; emit onfirst field packet,
 * suppress remainingtokens onlyafter successful boundedrender. */
static unsigned lm_field(const struct lm_plan*g,uintptr_t id){if(!g->ready||!id)return 0;for(unsigned i=0;i<7;i++)if(g->clock_id[i]==id)return 1;for(unsigned i=0;i<9;i++)if((g->coins&(1u<<i))&&g->coin_id[i]==id)return 3;for(unsigned f=0;f<2;f++)for(unsigned i=0;i<2;i++)if((g->star[f]&(1u<<i))&&g->star_id[f][i]==id)return 2;for(unsigned i=0;i<10;i++)if(g->fixed_id[i]==id)return i<8?1:i==8?3:2;return 0;}

#ifdef LM_PER_CALL
/* Per-call mapping preserves source primitive order/color: no wholefield
 * batching or suppression. Main must add exactready-gated G/slash emitpaths. */
static int lm_place(const struct lm_plan*g,const char*s,int x,int y,int*nx,int*ny){
 if(!g->ready||!s)return 0;
 if(x==107&&y==191&&s[0]=='T'&&s[1]=='i'&&s[2]=='m'&&s[3]=='e'&&!s[4]){*nx=g->time_x;*ny=183;return 1;}
 if(!s[0]||s[1])return 0;unsigned ch=(unsigned char)s[0];
 if(y==191){if(ch==':'&&(x==173||x==197)){*nx=g->time_pos[x==173?8:11];*ny=183;return 1;}
 static const unsigned char pos[]={148,156,164,180,188,204,212};for(unsigned i=0;i<7;i++)if(ch==(unsigned char)g->clock_ch[i]&&x==pos[i]+(ch=='1')){*nx=g->time_pos[5+i+(i>=3)+(i>=5)];*ny=183;return 1;}}
 if(y==200){if(ch=='G'&&x==213){*nx=g->gold_pos[g->gold_len];*ny=195;return 1;}for(unsigned i=0;i<g->gold_len;i++)if(ch==(unsigned char)g->coin_ch[i]&&x==204-8*(int)i+(ch=='1')){*nx=g->gold_pos[g->gold_len-1-i];*ny=195;return 1;}}
 if(y==196){if(ch=='/'&&x==68){*nx=g->star_pos[g->star_len[0]];*ny=195;return 1;}for(unsigned f=0;f<2;f++)for(unsigned i=0;i<g->star_len[f];i++)if(ch==(unsigned char)g->star_ch[f][i]&&x==(f?90:56)-12*(int)i+(ch=='1')){*nx=g->star_pos[(f?g->star_len[0]+1:0)+g->star_len[f]-1-i];*ny=195;return 1;}}
 return 0;
}

#endif
struct lm_lines{unsigned failed,mask;uintptr_t id[6];};
static int lm_line_add(struct lm_lines*g,const uint32_t*p,unsigned n,unsigned page,uintptr_t id){
 if(!p||n<3||p[2]!=0x34f61258)return 0;int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);if(y<315||y>395||(y-315)%16)return 0;unsigned r=(y-315)/16;
 static const unsigned short left[]={301,292,283,274,265,257},right[]={385,373,360,348,335,323};unsigned op=p[0]>>24;
 if(!id||x!=left[r]||n!=(op==0x64?4u:9u)||(op!=0x64&&op!=0x2c)){g->failed=1;return 1;}
 if(op==0x64){if(p[3]!=(2u<<16|(right[r]-left[r]))){g->failed=1;return 1;}}
 else{page=p[4]>>16;if(p[3]!=((unsigned)y<<16|right[r])||p[5]!=((unsigned)(y+2)<<16|left[r])||p[7]!=((unsigned)(y+2)<<16|right[r])){g->failed=1;return 1;}}
 if((page&511)!=0x6d||g->mask&(1u<<r)){g->failed=1;return 1;}g->mask|=1u<<r;g->id[r]=id;return 1;
}
/* Exact copied FT4 underline only. Rightend and allUV/color remain unchanged;
 * extendingleft stretches the existing horizontal line texture, not new art. */
static int lm_line_move(const struct lm_lines*g,uintptr_t id,uint32_t*out,unsigned n,unsigned row,int newleft){
 static const unsigned short left[]={301,292,283,274,265,257},right[]={385,373,360,348,335,323};
 if(g->failed||g->mask!=63||row>=6||g->id[row]!=id||n!=9||(out[0]>>24)!=0x2c||out[2]!=0x34f61258||(out[4]>>16&511)!=0x6d||newleft<223||newleft>left[row])return 0;
 unsigned y=158+10*row;if(out[1]!=(y<<16|left[row])||out[3]!=(y<<16|right[row])||out[5]!=((y+2)<<16|left[row])||out[7]!=((y+2)<<16|right[row]))return 0;
 out[1]=(out[1]&0xffff0000)|(unsigned)newleft;out[5]=(out[5]&0xffff0000)|(unsigned)newleft;return 1;
}
#endif
