#include <assert.h>
#include <stdio.h>
#include "menu_transform.h"
int main(void){
 uint32_t a[16]={0},o[32];
 assert(cc_xy(0x000a0014)==0x00050014);
 assert(cc_xy(0xfffdffff)==0xfffeffff);
 a[0]=0x20010203;a[1]=0x00100001;a[2]=0x00200002;a[3]=0x00300003;
 assert(cc_packet(a,4,o)==4);assert(o[1]==0x00080001&&o[3]==0x00180003);
 a[0]=0x7c808080;a[1]=0x0014000a;a[2]=0x12342010;cc_tpage=10;
 assert(cc_packet(a,3,o)==9);assert(o[0]==0x2c808080);assert(o[1]==0x000a000a);assert(o[7]==0x0012001a);assert(o[2]==a[2]);assert(o[4]==0x000a2020);
 a[0]=0xe4000000|(447<<10)|511;assert(cc_packet(a,1,o)==1);assert(o[0]==(0xe4000000|(223<<10)|511));
 a[0]=0x64808080;a[1]=0x00100002;a[2]=0x12340000;a[3]=0x00400040;assert(cc_packet(a,4,o)==9);assert(o[7]==0x00280042);
 puts("PASS: signed coordinates, flat triangle, fixed sprite conversion, clip-bottom, variable sprite");
 return 0;
}
