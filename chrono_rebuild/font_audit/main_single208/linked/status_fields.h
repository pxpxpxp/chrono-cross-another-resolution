#ifndef STATUS_FIELDS184_H
#define STATUS_FIELDS184_H
#include <stdint.h>
struct st_metric{int advance,lo,hi;};
typedef int(*st_metric_fn)(void*,unsigned,struct st_metric*);
struct st_digit{uintptr_t id;int16_t sx,dx;unsigned char ch;};
struct st_plan{unsigned failed,ready,seen,mask,epoch;uintptr_t label,profile;struct st_digit d[3];int16_t profile_end,value_end;};
static const uint16_t st_uv[]={0x1406,0x140e,0x1416,0x141f,0x1427,0x142f,0x1438,0x1440,0x1448,0x1450};
static void st_reset(struct st_plan*g){g->failed=g->ready=g->seen=g->mask=0;g->label=g->profile=0;}
static int st_add(struct st_plan*g,const uint32_t*p,unsigned n,unsigned page,unsigned epoch,uintptr_t id){
 if(!p||n<2)return 0;int x=(int16_t)p[1],y=(int16_t)(p[1]>>16);
 if(!((y==121&&(x==69||(x>=184&&x<=208)))||(x==52&&y==178)))return 0;
 if(n!=4&&n!=9)goto bad;if(!id||(p[0]>>24)!=(n==4?0x64:0x2c))goto bad;
 unsigned uv=p[2]&65535,cl=p[2]>>16,w,h;
 if(n==9){page=p[4]>>16;w=(int16_t)p[3]-x;h=(int16_t)(p[5]>>16)-y;if(p[3]!=((unsigned)y<<16|(unsigned)(x+w))||p[5]!=((unsigned)(y+h)<<16|(unsigned)x)||p[7]!=((unsigned)(y+h)<<16|(unsigned)(x+w)))goto bad;}else{w=p[3]&65535;h=p[3]>>16;}if(n==9){unsigned ur=(uv&0xff00)|((uv+w)&255),vb=(uv+256*h)&0xff00;if((p[4]&65535)!=ur||(p[6]&65535)!=(vb|(uv&255))||(p[8]&65535)!=(vb|(ur&255)))goto bad;}page&=511;
 if(g->seen&&g->epoch!=epoch)goto bad;g->seen=1;g->epoch=epoch;
 if(x==69){if(n!=9||uv!=0x8101||cl!=0x1832||page!=0x6c||w!=118||h!=10||g->label)goto bad;g->label=id;return 1;}
 if(y==178){if(n!=9||uv!=0x1483||cl!=0x36b6||page!=0x6c||w!=36||h!=10||g->profile)goto bad;g->profile=id;return 1;}
 unsigned d;for(d=0;d<10&&st_uv[d]!=uv;d++);if(d==10||cl!=0x34f6||page!=0x6d||h!=10||w!=(d==1?6:(d==0||d==6?7:8)))goto bad;
 int delta=200-x+(d==1);if(delta<0||delta>16||(delta&7))goto bad;unsigned slot=(unsigned)delta/8;if(g->mask&(1u<<slot))goto bad;g->mask|=1u<<slot;g->d[slot]=(struct st_digit){id,x,0,'0'+d};return 1;
 bad:g->failed=1;return 1;
}
static int st_width(st_metric_fn f,void*c,const char*s,int*lo,int*hi,int*advance){int p=0;*lo=999;*hi=-1;for(unsigned i=0;s[i];i++){struct st_metric m;if(i>=24||!f(c,(unsigned char)s[i],&m)||m.advance<1||m.advance>24||m.lo<0||m.hi<m.lo||m.hi>m.advance||(!m.hi&&s[i]!=32))return 0;if(m.hi){if(!i)*lo=m.lo;*hi=p+m.hi;}p+=m.advance;}*advance=p;return *hi>*lo;}
static unsigned st_finish(struct st_plan*g,unsigned mode,int complete,st_metric_fn f,void*c){g->ready=0;if(mode!=1||!complete||g->failed||!g->label||!g->profile||(g->mask!=1&&g->mask!=3&&g->mask!=7))return 0;int l,h,a;if(!st_width(f,c,"STAMINA RECOVERY",&l,&h,&a))return 0;int start=26+h-l+3,pen=0;unsigned count=g->mask==7?3:g->mask==3?2:1;int first=0;
 for(unsigned i=count;i-->0;){struct st_metric m;if(!f(c,g->d[i].ch,&m)||m.advance<1||m.advance>24||m.lo<0||m.hi<=m.lo||m.hi>m.advance)return 0;if(i==count-1)first=m.lo;g->d[i].dx=start+pen-first;g->value_end=start+pen+m.hi-first;pen+=m.advance;}
 if(g->value_end>214||!st_width(f,c,"Profile",&l,&h,&a))return 0;g->profile_end=30+h-l;if(g->profile_end+2>210)return 0;return g->ready=1;
}
static int st_equal(const char*a,const char*b){if(!a)return 0;for(unsigned i=0;i<24;i++){if(a[i]!=b[i])return 0;if(!a[i])return 1;}return 0;}
/* Metadata-only placement: caller retains color/order and emits canonicalrole8.
 * The helper input has already mapped source121 to baseline67,178 to89. */
static int st_place(const struct st_plan*g,const char*s,int x,int y,int*nx,int*ny){if(!g->ready||!s)return 0;if(x==69&&y==67&&st_equal(s,"STAMINA RECOVERY")){*nx=26;*ny=y;return 1;}if(x==52&&y==89&&st_equal(s,"Profile")){*nx=30;*ny=86;return 1;}if(y!=67||!s[0]||s[1])return 0;for(unsigned i=0;i<3;i++)if((g->mask&(1u<<i))&&x==g->d[i].sx&&s[0]==g->d[i].ch){*nx=g->d[i].dx;*ny=y;return 1;}return 0;}
#endif
