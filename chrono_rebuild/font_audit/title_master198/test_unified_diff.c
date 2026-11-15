#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define panel panel_old
#define shape shape_old
#define xs xs_old
#define glyph glyph_old
#define panel_reset panel_reset_old
#define accept accept_old
#define panel_add panel_add_old
#define panel_finish panel_finish_old
#define panel_id panel_id_old
#include "panel_contiguous.c"
#undef panel
#undef shape
#undef xs
#undef glyph
#undef panel_reset
#undef accept
#undef panel_add
#undef panel_finish
#undef panel_id
#define panel panel_new
#define shape shape_new
#define xs xs_new
#define glyph glyph_new
#define panel_reset panel_reset_new
#define accept accept_new
#define panel_add panel_add_new
#define panel_finish panel_finish_new
#define panel_id panel_id_new
#include "panel_unified.c"
#undef panel
#undef shape
#undef xs
#undef glyph
#undef panel_reset
#undef accept
#undef panel_add
#undef panel_finish
#undef panel_id
static void compare(U id,U*p){struct panel_old a;struct panel_new b;memset(&a,0,sizeof a);memset(&b,0,sizeof b);panel_reset_old(&a);panel_reset_new(&b);panel_add_old(&a,id,p);panel_add_new(&b,id,p);assert(!memcmp(&a,&b,sizeof a));}
int main(int n,char**v){assert(n==2);unsigned char*b=malloc(0x200000);FILE*f=fopen(v[1],"rb");assert(f&&fread(b,1,0x200000,f)==0x200000);fclose(f);U p[10];unsigned tests=0;
for(unsigned i=0;i<59;i++){unsigned id=0x1cad4c+40*i;memcpy(p,b+id,40);compare(id,p);for(unsigned bit=0;bit<320;bit++){p[bit/32]^=1u<<(bit%32);compare(id,p);p[bit/32]^=1u<<(bit%32);tests++;}compare(id+4,p);compare(0,p);compare(0x200000,p);}
U seed=12345;for(unsigned i=0;i<100000;i++){for(unsigned j=0;j<10;j++){seed=seed*1664525+1013904223;p[j]=seed;}if(i&1){p[1]=0x2c808080;p[3]=(p[3]&65535)|0x2c3c0000;p[2]=(p[2]&65535)|((332+((i>>1)%4)*12)<<16);}compare(0x1cad4c,p);}
free(b);printf("PASS exact old/new state equality 59 packets,%u bit mutations,100000random,IDbounds\n",tests);}
