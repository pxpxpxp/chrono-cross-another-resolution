#include <assert.h>
#include <stdio.h>
#include <string.h>
#define panel old_panel
#define panel_reset old_reset
#define panel_add old_add
#define panel_finish old_finish
#include "panel_probe.c"
#undef panel
#undef panel_reset
#undef panel_add
#undef panel_finish
#include "panel_compact.c"
static void check(U*p){struct old_panel a;struct panel b;memset(&a,0xa5,sizeof a);memset(&b,0xa5,sizeof b);old_reset(&a);panel_reset(&b);old_add(&a,4,p);panel_add(&b,4,p);assert(!memcmp(&a,&b,sizeof a));assert(old_finish(&a,1,1)==panel_finish(&b,1,1));}
int main(void){U p[10];for(unsigned i=0;i<56;i++){p[0]=0x09ffffff;p[1]=0x2c808080;memcpy(p+2,sig[i],32);check(p);for(unsigned w=0;w<10;w++)for(unsigned k=0;k<32;k++){p[w]^=1u<<k;check(p);p[w]^=1u<<k;}}
unsigned r=1;for(unsigned i=0;i<100000;i++){for(unsigned j=0;j<10;j++){r=r*1664525+1013904223;p[j]=r;}if(i&1){p[1]=0x2c808080;p[3]=(p[3]&65535)|0x2c3c0000;p[2]=(p[2]&65535)|((332+18*(i%3))<<16);}check(p);}puts("PASS exact56signatures,17920singlebitmutations,100000random packets preserve collector behavior");}
