#ifndef WIDE_CARD179_H
#define WIDE_CARD179_H
#include <stdint.h>
#include "native_grid.h"
struct wc_spec{uint16_t uv,x;unsigned char y,w,h,n,dl,dr;};
static const struct wc_spec wc_specs[]={
{0x113,250,42,8,8,9,0,0},
{0x11c,258,42,8,8,4,0,2},
{0x11c,266,42,8,8,4,2,5},
{0x11c,274,42,8,8,4,5,8},
{0x11c,282,42,8,8,4,8,11},
{0x11c,290,42,8,8,4,11,14},
{0x11c,298,42,8,8,4,14,17},
{0x11c,306,42,8,8,4,17,20},
{0x11c,314,42,8,8,4,20,23},
{0x11c,322,42,8,8,4,23,26},
{0x11c,330,42,8,8,4,26,29},
{0x11c,338,42,8,8,4,29,32},
{0x11c,346,42,8,8,4,32,35},
{0x11c,354,42,8,8,4,35,38},
{0x11c,362,42,8,8,4,38,41},
{0x11c,370,42,8,8,4,41,44},
{0xa37,378,64,8,8,9,44,44},
{0x152,378,50,2,14,4,44,44},
{0x152,414,50,2,14,4,44,44},
{0xa49,410,64,8,8,9,44,44},
{0x12e,418,42,8,8,4,44,44},
{0xa13,250,116,8,8,9,0,0},
{0x1055,258,121,128,3,9,0,44},
{0x1058,386,121,32,3,4,44,44},
{0xa25,418,116,8,8,9,44,44},
{0x2801,250,50,3,66,9,0,0},
{0x2801,423,50,3,66,9,44,44},
{0x137,378,42,8,8,9,44,44},
{0x149,410,42,8,8,9,44,44},
{0x140,386,42,8,8,4,44,44},
{0x140,394,42,8,8,4,44,44},
{0x140,402,42,8,8,4,44,44},
{0xa40,386,64,8,8,4,44,44},
{0xa40,394,64,8,8,4,44,44},
{0xa40,402,64,8,8,4,44,44},
{0x1158,258,66,96,2,4,0,44},
};
struct wc_plan{unsigned failed,ready,mask[3][2],epoch[3];uintptr_t id[3][36];};
static void wc_reset(struct wc_plan*g){g->failed=g->ready=0;for(unsigned c=0;c<3;c++){g->mask[c][0]=g->mask[c][1]=0;}}
static int wc_add(struct wc_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(!p||n<3||p[2]>>16!=0x34f6)return 0;int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);if(y<42||y>292)return 0;unsigned c=(unsigned)(y-42)/84;int xx=x-16*c,yy=y-84*c;if(c>2||xx<250||xx>426)return 0;
 unsigned uv=p[2]&65535,known=0,i;for(i=0;i<36;i++){if(wc_specs[i].uv==uv)known=1;if(wc_specs[i].uv==uv&&wc_specs[i].x==xx&&wc_specs[i].y==yy)break;}if(i==36){if(known)g->failed=1;return known;}const struct wc_spec*s=&wc_specs[i];
 if(!id||n!=s->n||(p[0]>>24)!=(n==9?0x2c:0x64)){g->failed=1;return 1;}
 if(n==9){page=p[4]>>16;if(p[3]!=((uint32_t)y<<16|(unsigned)(x+s->w))||p[5]!=((uint32_t)(y+s->h)<<16|(unsigned)x)||p[7]!=((uint32_t)(y+s->h)<<16|(unsigned)(x+s->w))){g->failed=1;return 1;}}
 else if(p[3]!=((unsigned)s->h<<16|s->w)){g->failed=1;return 1;}
 unsigned bit=1u<<(i&31),bank=i>>5;if((page&511)!=0x6d||(g->mask[c][bank]&bit)||((g->mask[c][0]||g->mask[c][1])&&g->epoch[c]!=epoch)){g->failed=1;return 1;}g->mask[c][bank]|=bit;g->epoch[c]=epoch;g->id[c][i]=id;return 1;
}
static unsigned wc_finish(struct wc_plan*g,unsigned cards,unsigned grids,int complete){g->ready=0;if(!complete||g->failed||cards!=grids||(cards!=1&&cards!=3&&cards!=7))return 0;for(unsigned c=0;c<3;c++){unsigned active=cards&(1u<<c);if(g->mask[c][0]!=(active?0xffffffffu:0)||g->mask[c][1]!=(active?15u:0))return 0;}return g->ready=cards;}
/* Copied FT4 after ordinary Main half-height conversion. UV, color and
 * command order are untouched; exact registered left/right X move; only nameunderline moves Y+1. */
static int wc_move(const struct wc_plan*g,uintptr_t id,uint32_t*out,unsigned n,unsigned single){if(!g->ready||!id||!out||n!=9||(out[0]>>24)!=0x2c||(out[4]>>16&511)!=0x6d)return 0;unsigned c,i;for(c=0;c<3;c++)if(g->ready&(1u<<c)){for(i=0;i<36&&g->id[c][i]!=id;i++);if(i<36)break;}if(c==3)return 0;const struct wc_spec*s=&wc_specs[i];unsigned x=s->x+16*c,y=(s->y+84*c)>>1,b=(s->y+84*c+s->h)>>1;
 if(out[2]!=(0x34f60000u|s->uv)||out[1]!=(y<<16|x)||out[3]!=(y<<16|(x+s->w))||out[5]!=(b<<16|x)||out[7]!=(b<<16|(x+s->w)))return single?-1:0;
 if(single){unsigned left=x<258?x:x<378?258+(x-258)*5/3:x+80;unsigned right=x+s->w;right=right<258?right:right<378?258+(right-258)*5/3:right+80;
 unsigned top,bottom;if(i==35){top=38;bottom=39;}else if((i>=16&&i<=20)||(i>=27&&i<=34)){top=y;bottom=b;}else{unsigned yy=s->y,bb=s->y+s->h;top=yy<=50?yy/2:yy>=116?112+(yy-116)/2:25+(yy-50)*87/66;bottom=bb<=50?bb/2:bb>=116?112+(bb-116)/2:25+(bb-50)*87/66;}
 if(c||left<250||right>506||top<21||bottom>116||right<=left||bottom<=top)return -1;out[1]=top<<16|left;out[3]=top<<16|right;out[5]=bottom<<16|left;out[7]=bottom<<16|right;return 1;}
 if(i==35){y++;b++;}out[1]=(y<<16)|(x+s->dl);out[5]=(b<<16)|(x+s->dl);out[3]=(y<<16)|(x+s->w+s->dr);out[7]=(b<<16)|(x+s->w+s->dr);return 1;}
/* Restore and shift only an exact ordinary half-height native cell.
 * Source identity and whole-layout readiness remain mandatory. */
static int wc_grid_move(const struct wc_plan*g,const struct ng_plan*ng,uintptr_t id,uint32_t*out,unsigned n){if(!g->ready||ng->ready!=g->ready||!id||!out||n!=9||(out[0]>>24)!=0x2c||out[2]!=0x36f6b0f0||(out[4]>>16&511)!=0x0d||(out[4]&65535)!=0xb0f5||out[6]!=0xb3f0||out[8]!=0xb3f5)return 0;unsigned c,i;for(c=0;c<3;c++)if(g->ready&(1u<<c)){for(i=0;i<13&&ng->id[c][i]!=id;i++);if(i<13)break;}if(c==3)return 0;unsigned col=i<12?i/3:4,row=i<12?i%3:1,x=381+16*c+4*col,y=29+42*c+row;
 if(out[1]!=(y<<16|x)||out[3]!=(y<<16|(x+5))||out[5]!=((y+1)<<16|x)||out[7]!=((y+1)<<16|(x+5)))return 0;
 unsigned target=25+42*c+2*row;x+=44;out[1]=(target<<16)|x;out[3]=(target<<16)|(x+5);out[5]=((target+3)<<16)|x;out[7]=((target+3)<<16)|(x+5);return 1;}
#endif
