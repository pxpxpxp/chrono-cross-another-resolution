#include <assert.h>
#include <stdio.h>
#define CC_PARTY
#include "menu_transform.h"
static int sprite_y(unsigned clut,int x,int y,int mode){
 uint32_t in[]={0x64808080,(uint16_t)x|((uint32_t)(uint16_t)y<<16),clut<<16,8u|(8u<<16)},out[16];
 cc_status_view=mode;cc_tpage=12;assert(cc_packet(in,4,out)==9);return (int16_t)(out[1]>>16);
}
int main(void){
 assert(sprite_y(0x7000,16,224,3)==112); /* portrait excluded */
 assert(sprite_y(0x3038,64,256,3)==128); /* checker art excluded */
 assert(sprite_y(0x33b6,64,256,3)==128); /* ornaments excluded */
 assert(sprite_y(0x34f6,42,180,3)==106);
 assert(sprite_y(0x34f6,42,380,3)==198);
 assert(sprite_y(0x35b6,47,392,3)==204);
 assert(sprite_y(0x34f6,253,332,2)==164);
 assert(sprite_y(0x34f6,253,420,2)==214);
 assert(sprite_y(0x3636,310,341,2)==168);
 assert(sprite_y(0x3038,256,384,2)==192);
 assert(sprite_y(0x34f6,253,332,1)==166); /* Status unaffected */
 for(int r=0;r<3;r++){uint32_t in[]={0x64808080,90u|((90u+16u*r)<<16),0x34f656d4,7u|(8u<<16)},out[16];cc_status_view=3;assert(cc_packet(in,4,out)==9);assert((out[1]>>16)==44u+10u*r);assert((out[5]>>16)==48u+10u*r);}
 for(int r=0;r<2;r++){uint32_t in[]={0x205454d4,202u|((350u+18u*r)<<16),202u|((362u+18u*r)<<16),225u|((356u+18u*r)<<16)},out[16];cc_status_view=6;assert(cc_packet(in,4,out)==4);assert((out[1]>>16)==181u+14u*r);}
 {uint32_t in[]={0x4cffffff,0x00610049,0x0061006a,0x0082006a,0x00820049,0x55555555},out[16];cc_status_view=6;assert(cc_packet(in,6,out)==6);assert(out[5]==0x55555555);assert(out[1]==0x00300049);assert(out[4]==0x00410049);}
 {uint32_t in[]={0x48ffffff,0x00640010,0x00800020,0x50005000},out[16];cc_status_view=6;cc_packet(in,4,out);assert(out[3]==0x50005000);assert(out[2]==0x00400020);}
 {uint32_t in[]={0x5cffffff,0x00640010,0x00abcdef,0x00800020,0x55555555},out[16];cc_status_view=6;cc_packet(in,5,out);assert(out[4]==0x55555555);assert(out[2]==0x00abcdef);assert(out[3]==0x00400020);}
 {uint32_t in[]={0x2c808080,84u|(238u<<16),0x34f61201,87u|(238u<<16),0,84u|(302u<<16),0,87u|(302u<<16),0},out[16];cc_status_view=6;cc_packet(in,9,out);assert(out[1]>>16==119);assert(out[5]>>16==151);cc_status_view=1;cc_packet(in,9,out);assert(out[5]>>16==151);}
 assert(sprite_y(0x3038,320,320,6)==160); /* background remains unchanged */
 /* Three-card Main bounds: the third card must end before menu baseline148. */
 for(int card=0;card<3;card++){
  assert(sprite_y(0x34f6,300,42+84*card,0)==11+44*card);
  assert(sprite_y(0x34f6,300,121+84*card,0)==11+44*card+(79*23)/40);
 }
 for(int row=0;row<6;row++)assert(sprite_y(0x34f6,300,304+16*row,0)==148+11*row);
 for(int c=0;c<3;c++)for(int d=0;d<3;d++){
  assert(cc_main_hp_x(286+16*c+12*d,71+84*c)==286+16*c+8*d);
  assert(cc_main_hp_x(334+16*c+12*d,71+84*c)==330+16*c+8*d);
  assert(cc_main_hp_x(335+16*c+12*d,71+84*c)==330+16*c+8*d); /* native centered1 */
 }
 puts("PASS: scoped party geometry including three-card Main/menu separation");
}
