/* Diagnostic 240p command transform. Original code, not emulator or game code.
 * Scoped to verified naming overlay. Does not write source DMA packets.
 * Prototype; not yet a game-side patch. */
#include <stdint.h>
static uint32_t cc_tpage;
#ifdef CC_PARTY
#ifndef CC_ALLOCATE_MODAL
#define CC_ALLOCATE_MODAL (*(uint32_t*)0x801f3308)
#endif
static unsigned cc_status_view;
static unsigned cc_main_ready;
static unsigned cc_shift_left;
static unsigned cc_description;
static int cc_marker_shift;
/* Verified native Main HP cells are 12px apart; native 240p digit advance is8. */
static int cc_main_hp_x(int px,int py){int c=py<150?0:py<230?1:2,x=px-16*c,base=x<323?286:334;return 16*c+base-(base==334?4:0)+8*((x-base)/12);}
#endif
static uint32_t cc_xy(uint32_t v) {
  int y=(int16_t)(v>>16),x=(int16_t)v;
  #ifdef CC_PARTY
  int yy=(y>>1)+cc_marker_shift;
  if(cc_description==1)yy=164+((y-332)*50)/88;
  else if(cc_description==2)yy-=2;
  if(cc_status_view==3&&cc_shift_left){if(cc_shift_left==2)yy+=8;else if(y>=300)yy=166+((y-300)*2)/5;else if(y>=180)yy+=16;}
  if(!cc_status_view&&x>=250&&y>=42&&y<294){unsigned card=(unsigned)(y-42)/84;yy=cc_main_ready?(y>>1):11+44*card+((y-42-84*card)*23)/40;}
  else if(!cc_status_view&&x>=250&&y>=300&&y<=420)yy=cc_main_ready?152+((y-304)*10)/16:148+((y-304)*11)/16;
#else
  int yy=(x>=250 && y>=340 && y<=420)?172+((y-352)*3)/4:(y>>1);
#endif
  return (v&65535)|((uint32_t)(uint16_t)yy<<16);
}
static __attribute__((noinline,minsize)) int cc_packet(const uint32_t *in,int n,uint32_t *out
#ifdef CC_PARTY
,unsigned profile_mode
#endif
) {
 int op=in[0]>>24, i; for(i=0;i<n;i++)out[i]=in[i];
#ifdef CC_PARTY
 cc_shift_left=0;cc_description=0;cc_marker_shift=0;
 if(cc_status_view==2&&n>=3&&(op&4)&&((op>=0x20&&op<0x40)||(op>=0x60&&op<0x80))){unsigned clut=in[2]>>16;int x=(int16_t)in[1],y=(int16_t)(in[1]>>16);
  if(x>=250&&x<=490&&y>=332&&y<=420&&clut==0x34f6)cc_description=1;
  if(x>=250&&x<=490&&y>=340&&y<=350&&clut==0x3636)cc_description=2;
 }
 if(cc_status_view==3&&n>=3&&(op&4)&&((op>=0x20&&op<0x40)||(op>=0x60&&op<0x80))){
  unsigned clut=in[2]>>16;int x=(int16_t)in[1];
  if(x>=40&&x<=220&&clut==0x35b6)cc_shift_left=2;
  if(x>=40&&x<=220&&(clut==0x34f6||clut==0x36b6||clut==0x2c20||clut==0x1832))cc_shift_left=1;
 }
 /* Reorder modal only: native choice triangles have 18px source steps. */
 if(cc_status_view==7&&CC_ALLOCATE_MODAL==4&&op==0x20&&n==4){
  int x=(int16_t)in[1],y=(int16_t)(in[1]>>16);
  if(x==257&&(y==366||y==384||y==402)&&in[2]-in[1]==0x000c0000u&&in[3]-in[1]==0x00060017u)cc_marker_shift=y==366?-2:y==384?-1:0;
 }
 /* Native comparison arrows share the expanded stat row baselines. */
 if(cc_status_view==3&&n>=4&&(op==0x64||op==0x2c)&&in[2]==0x34f656d4){
  int x=(int16_t)in[1],y=(int16_t)(in[1]>>16);
  if((x==90||x==179)&&(y==90||y==106||y==122))cc_marker_shift=(44+11*((y-90)/16))-(y>>1);
 }
 if(cc_status_view==6&&op==0x20&&n==4){
  int x=(int16_t)in[1],y=(int16_t)(in[1]>>16);
  if(x==202&&(y==350||y==368)&&(int16_t)in[2]==202&&(int16_t)in[3]==225&&(int16_t)(in[2]>>16)==y+12&&(int16_t)(in[3]>>16)==y+6)cc_marker_shift=y==350?6:11;
 }
 /* Exclude full-screen art and backdrop even when a UI texture page is shared. */
 if(cc_shift_left&&op<0x40){int stride=1+!!(op&4)+!!(op&16),v=(op&8)?4:3;
  for(int j=0;j<v;j++){int x=(int16_t)in[1+j*stride];if(x<40||x>220)cc_shift_left=0;}
 }
 if(cc_status_view==3&&op==0x20&&n==4&&(in[0]&0xffffff)==0x161696){
  cc_shift_left=1;for(int j=1;j<4;j++){int x=(int16_t)in[j];if(x<40||x>220)cc_shift_left=0;}
 }
#endif
#ifdef CC_COPY_ONLY
 return n;
#endif
 if(op>=0x20&&op<0x40){
  int tex=op&4,gour=op&16,verts=(op&8)?4:3,stride=1+!!tex+!!gour;
  if(tex)cc_tpage=(in[gour?5:4]>>16)&0x1ff;
#ifdef CC_PARTY
  int shift=profile_mode==8&&op==0x2c&&n==9&&((in[1]==0x00c400f3&&in[2]==0x2c205600)||(in[1]==0x00dc00f3&&in[2]==0x2c205510));
  for(i=0;i<verts;i++){uint32_t v=cc_xy(in[1+i*stride]);out[1+i*stride]=(v&0xffff0000)|(uint16_t)(v-11*shift);}
#else
  for(i=0;i<verts;i++)out[1+i*stride]=cc_xy(in[1+i*stride]);
#endif
 }else if(op>=0x40&&op<0x60){
  int gour=op&16;
  for(i=1;i<n;i+=1+!!gour){
   /* GP0 polyline terminators are commands, not XY coordinates. */
   if((op&8)&&(in[i]&0xf000f000u)==0x50005000u)break;
   out[i]=cc_xy(in[i]);
  }
 }else if(op>=0x60&&op<0x80){
#ifdef CC_NO_SPRITE
  out[1]=cc_xy(in[1]); return n;
#endif
  int tex=op&4,shape=(op>>3)&3,w,h;
  if(shape==0){w=in[tex?3:2]&65535;h=in[tex?3:2]>>16;}
  else w=h=(shape==1?1:shape==2?8:16);
  int x=(int16_t)in[1],y=(int16_t)(in[1]>>16), y0=y>>1,y1=(y+h)>>1;
  if(tex){
   #ifdef CC_PARTY
   y0=(int16_t)(cc_xy(in[1])>>16);y1=(int16_t)(cc_xy((uint16_t)x|((uint32_t)(uint16_t)(y+h)<<16))>>16);
#endif
   int u=in[2]&255,v=(in[2]>>8)&255;
   out[0]=(in[0]&0xffffff)|((0x2c|(op&3))<<24);
   out[1]=(uint16_t)x|((uint32_t)(uint16_t)y0<<16);
   out[2]=in[2];
   out[3]=(uint16_t)(x+w)|((uint32_t)(uint16_t)y0<<16);
   out[4]=((u+w)&255)|(v<<8)|(cc_tpage<<16);
   out[5]=(uint16_t)x|((uint32_t)(uint16_t)y1<<16);
   out[6]=u|(((v+h)&255)<<8);
   out[7]=(uint16_t)(x+w)|((uint32_t)(uint16_t)y1<<16);
   out[8]=((u+w)&255)|(((v+h)&255)<<8);
   return 9;
  }
  out[0]=(in[0]&0xffffff)|((0x60|(op&3))<<24);
  out[1]=cc_xy(in[1]);out[2]=w|((y1-y0)<<16);return 3;
 }else if(op==0xe1)cc_tpage=in[0]&0x1ff;
 else if(op==0xe3||op==0xe4){unsigned y=(in[0]>>10)&511;out[0]=(in[0]&~(511u<<10))|((y>>1)<<10);}
 else if(op==0xe5){int y=(int)(in[0]<<10)>>21;out[0]=(in[0]&~(2047u<<11))|(((y>>1)&2047)<<11);}
 return n;
}
