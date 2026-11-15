/* Chrono Cross: Another Resolution - private persistent party-menu research.
 * Main/Status runtime evidence exists; other menus and hardware remain unverified.
 * Not a distributable patch or parity claim. */
#define CC_PARTY
#include "menu_transform.h"
#define CC_SR_TYPES_ONLY
#include "status_text_runs.h"
#define CC_SCRATCH_BYTES 0x15000u
#define CC_PACKET_WORDS 0x4c00u
_Static_assert(CC_PACKET_WORDS*sizeof(uint32_t)+sizeof(struct cc_sr_context)<=CC_SCRATCH_BYTES,"profile context exceeds existing scratch allocation");
extern int cc_profile_scan(struct cc_sr_context*,const uint8_t*,unsigned,uint32_t,unsigned);
#ifndef CC_DIAG
#define CC_DIAG 0x80185f00
#endif
#define PTR(a) ((uint32_t*)(uintptr_t)(a))
static uint32_t *last,*scratch,*limit;
static unsigned bank;
static unsigned suspend_packets;
static volatile unsigned rebuilding;
static uint32_t * volatile prepared_ot[2];
/* One bounded packet bank, GPU-drained before every reuse. Preload/character-change and exit paths release
 * after invalidation and GPU drain; all remaining menu paths still need audit. */
static int acquire_scratch(void){
 if(suspend_packets)return 0;
 if(scratch)return 1;
 uint32_t h=*PTR(0x8007ee48);int found=0;
 for(unsigned n=0;n<1024;n++){
  if(h<0x80010000||h>0x801ffff8||(h&3))break;
  uint32_t *p=PTR(h),next=p[0],meta=p[1];
  if(((meta>>21)&7)==0&&next>h+8&&next-h-8>=CC_SCRATCH_BYTES+8)found=1;
  uint32_t prev=0x80000000|((meta&0x1fffff)<<2);
  if(prev==h||prev<0x80010000||prev>=h)break;
  h=prev;
 }
 if(!found)return 0;
 scratch=((uint32_t*(*)(unsigned,unsigned,unsigned))0x8003d8f4)(CC_SCRATCH_BYTES,1,2);
 PTR(CC_DIAG)[2]=(uintptr_t)scratch;return scratch!=0;
}
static uint32_t *emit_rect(uint32_t*out,int x,int y,int w,unsigned color){
 if(out+4>=limit)return 0;
 if(last)*last=(*last&0xff000000)|((uintptr_t)out&0xffffff);
 out[0]=0x03ffffff;out[1]=0x60000000|color;
 out[2]=(uint16_t)x|((uint32_t)(uint16_t)y<<16);out[3]=w;
 last=out;return out+4;
}
static unsigned encode(unsigned c){static const unsigned char map[]={32,103,104,116,0,106,107,115,33,34,0,0,36,35,38,39,40,41,42,43,44,45,46,47,48,49,109,0,0,102,0,110,0,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,0,0,0,0,0,0,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101};return c>=32&&c<=122?map[c-32]:0;}
static __attribute__((noinline,minsize)) unsigned color(unsigned raw){return ((raw&0x7f7f7f)*2)|(((raw&0x808080)>>7)*255);}
static const uint16_t *font(unsigned c){unsigned k=encode(c);return k?(const uint16_t*)(0x800567d0+(k-32)*22):0;}
static int text_end_x;
static __attribute__((minsize,noinline)) uint32_t *text_scale(uint32_t*out,const char*s,int x,int y,unsigned color,int scale){
 while(*s){unsigned c=(unsigned char)*s++,k=encode(c);const uint16_t*g=k?(const uint16_t*)(0x800567d0+(k-32)*22):0;
  if(g){for(int row=0;row<11;){unsigned bits=g[row];int height=1;while(row+height<11&&g[row+height]==bits)height++;int col=0;
   while(col<11){if(!(bits&(0x8000u>>col))){col++;continue;}int firstcol=col;
    while(col<11&&(bits&(0x8000u>>col)))col++;
    out=emit_rect(out,x+firstcol*scale,y+row,((height<<16)|((col-firstcol)*scale)),color);if(!out)return 0;
   }row+=height;}x+=scale*((const unsigned char*)0x80072580)[k-32];
  }
 }
 text_end_x=x;return out;
}

static uint32_t *text(uint32_t*out,const char*s,int x,int y,unsigned color){return text_scale(out,s,x,y,color,2);}
#ifndef CC_ALLOCATE_MODAL
#define CC_ALLOCATE_MODAL (*(uint32_t*)0x801f3308)
#endif
static __attribute__((cold,noinline,minsize)) int font_y(int x,int y){
 switch(cc_status_view){
 case 0:
  if(x>=250&&y>=48&&y<300){unsigned card=(unsigned)(y-48)/84;return 12+11*(4*card+((y-48-84*card)>>4));}break;
 case 1:
  if(x<240&&y>=48&&y<=130)return 25+10*((y-48)/16);break;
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

extern unsigned cc_alnum_glyph(unsigned uv);
static __attribute__((noinline,minsize)) unsigned glyph_code(uint32_t uv){
static const uint16_t keys[]={0x2f6e,0x3d77,0x31c7,0x3f7e,0x3f6f,0x21cd,0x3d30,0x31ec,0x3f35,0x3f43,0x3f5f,0x3d1e,0x3f56,0x289d,0x2f06,0x21b8,0x3f4c,0x3fae,0x2e6e,0x3f87,0x2162,0x2f20,0x2fe3,0x3d14,0x3f0b,0x3d05,0x3f68,0x21c3,0x172,0x17c,0x185,0x190,0x198,0x1a3,0x1ad,0x1b7,0x1c1,0x1ca,0x1406,0x140e,0x1416,0x141f,0x1427,0x142f,0x1438,0x1440,0x1448,0x1450,0x2f64,0x1499,0x2f83,0x21a1,0x31da};
static const unsigned char vals[]={83,116,97,117,115,69,108,101,109,110,113,105,112,46,73,67,111,122,83,118,47,76,100,104,103,102,114,68,48,49,50,51,52,53,54,55,56,57,48,49,50,51,52,53,54,55,56,57,82,37,85,65,99};
unsigned clut=uv>>16,first,end;if(clut==0x2c20)return cc_alnum_glyph((uint16_t)uv);else if(clut==0x34f6){first=0;end=sizeof(vals);}else return 0;
for(unsigned i=first;i<end;i++)if(keys[i]==(uint16_t)uv)return vals[i];return 0;}
struct Label {unsigned short uv,size,offset;};
static const unsigned short label_cluts[]={0x34f6,0x36b6,0x1832,0x34b6};
static const char label_pool[]="Allocate / Use Elements\000Member's Condition\000Change Equipment\000STAMINA RECOVERY\000Configuration\000SELECT button\000START button\000Accessories\000MEMORY CARD\000Operations\000Customize\000Key Items\000Element\000Profile\000Block#\000INNATE\000M.DEF.\000M.RES.\000Memory\000Weapon\000Armor\000Level\000ACC.\000AGL.\000ATK.\000Card\000EVD.\000MAG.\000MGC.\000STR.\000Slot\000HIT\000Key\000HP\0001\0002\000Controller\000Analog Controller (DUALSHOCK\000)\000";
static const struct Label words[]={
{0x5f08,35431,43}, /* Change Equipment */
{0x4b84,35381,163}, /* Key Items */
{0x3ab7,35399,77}, /* Configuration */
{0x5576,35411,130}, /* MEMORY CARD */
{0x14b1,35392,142}, /* Operations */
{0x5f70,35442,0}, /* Allocate / Use Elements */
{0x4cba,35091,23}, /*  */
{0x2002,2599,16573}, /* Block# */
{0x14a8,2620,16537}, /* Customize */
{0x3990,2356,16601}, /* Memory */
{0x3940,2338,16642}, /* Card */
{0x38e9,2582,16667}, /* Slot */
{0x2d0a,2311,16683}, /* 1 */
{0x2d11,2310,16685}, /* 2 */
{0x207e,2606,16557}, /* Element */
{0x20e2,2589,16621}, /* Level */
{0x202b,3118,16608}, /* Weapon */
{0x23ac,1798,16406}, /* s */
{0x205a,2596,16615}, /* Armor */
{0x883,2887,16502}, /* Accessories */
{0x207e,2613,16399}, /* Elements */
{0x8cb,3093,16676}, /* Key */
{0x8e0,2591,16551}, /* Items */
{0x1d9,35862,296}, /* HP */
{0x7301,2586,33046}, /* STR. */
{0x733c,2588,33011}, /* ACC. */
{0x7376,2589,33036}, /* MAG. */
{0x731f,2586,32980}, /* RES. */
{0x735b,2583,33016}, /* AGL. */
{0x7397,2599,32978}, /* M.RES. */
{0x66ca,2339,32964}, /* INNATE */
{0x8101,2678,32828}, /* STAMINA RECOVERY */
{0x6501,2586,33021}, /* ATK. */
{0x653b,2588,33056}, /* HIT */
{0x651f,2584,32973}, /* DEF. */
{0x655b,2593,33031}, /* EVD. */
{0x6580,2589,33041}, /* MGC. */
{0x65a1,2597,32971}, /* M.DEF. */
{0x1483,2596,16565}, /* Profile */
{0x5508,35437,24}, /* Member's Condition */
{0x8fc0,2334,32866}, /* button */
{0x2c6e,2618,16687}, /* Controller: top caption only */
{0x2c46,3112,16698}, /* Native Analog Controller (DUALSHOCK; trademark stays art */
{0x2ca8,3109,16697}, /* suppressed source fragment: empty pool terminator */
{0x2cd0,3115,16697}, /* suppressed source fragment */
{0x2cfc,3331,16727}, /* closing parenthesis */
{0x51a0,1816,49257}, /* START button */
{0x5084,2076,49243}, /* SELECT button */
};
void cc_allocate_prepare(void);void cc_allocate_init(void);
__attribute__((minsize)) uint32_t *cc_draw_impl(uint32_t *head,unsigned mode){
 if(mode==0&&*PTR(0x801f3214)==0x801df710&&*PTR(0x801f3234)==0x801df874){*PTR(0x801f3214)=(uintptr_t)cc_allocate_prepare;*PTR(0x801f3234)=(uintptr_t)cc_allocate_init;}
 cc_status_view=mode;
 if(mode!=1)rebuilding=0;
 ((void(*)(int))0x80011fb0)(0); /* Never mutate an in-flight DMA bank. */
 uint32_t *original=head;if(!acquire_scratch())return original;
 struct cc_sr_context *runs=(struct cc_sr_context*)(scratch+CC_PACKET_WORDS);
 int profile_ok=(cc_status_view<=7)&&cc_profile_scan(runs,(const uint8_t*)0x80000000,0x200000,(uintptr_t)head,mode==5&&(unsigned)(*(unsigned*)0x801f4110-2)<2?8:cc_status_view);
 int profile_done=0;
 uint32_t *out=scratch,*first=out;limit=out+CC_PACKET_WORDS;last=0;cc_tpage=0;
 unsigned count=0,labels=0;
 while(count++<4096){if((uintptr_t)head<0x80000000||(uintptr_t)head>0x801ffbfc)return original;uint32_t tag=*head;unsigned n=tag>>24;
  if(n){if(out+(n>11?n:11)+1>=limit)return original;
   const char *replacement;int rx,ry;char onechar[2];
   unsigned op=head[1]>>24;
   if(op==0x2c&&n>=9)cc_tpage=(head[5]>>16)&511;
   if(profile_ok&&(op==0x64||op==0x66||op==0x2c||op==0x2e)&&n>=4&&(head[3]>>16)==(mode==6?0x2c28:0x2c20)){
    int x=(int16_t)head[2],y=(int16_t)(head[2]>>16);
    if(cc_sr_region(runs->mode,x,y)&&!cc_sr_preserved_icon(runs->mode,head[3]&65535)){
     for(unsigned r=0;r<runs->lines;r++){struct cc_sr_line*l=&runs->line[r];if(x>=l->x-1&&x<=l->end_x&&y>=l->y&&y<=l->y+12&&!(profile_done&(1u<<r))){/* Allocate detail uses header344, blank362, body380/398. Remove only that blank line when complete profile ends398. */ int ly=l->y;if(mode==7&&l->x==261&&ly>=380&&runs->line[runs->lines-1].y==398)ly-=18;uint32_t*begin=out;out=text_scale(out,l->text,l->x+(runs->mode==8?4*(l->x==116)-12*(l->x==262&&(ly==196||ly==220)):0),font_y(l->x,ly),color(l->rgb),1);if(!out)return original;if(runs->mode==5&&ly>250){int dx=(l->end_x-text_end_x)>>1;for(;begin<out;begin+=4)begin[2]=(begin[2]&0xffff0000)|(uint16_t)((int16_t)begin[2]+dx);}profile_done|=1u<<r;break;}}
     goto next_packet;
    }
   }
   unsigned ch=((op==0x64||op==0x2c)&&n>=4)?glyph_code(head[3]):0;int stat_dx=0;
   if((op==0x64||op==0x2c)&&n>=4){
    unsigned width=op==0x64?head[4]&65535:(head[4]&65535)-(head[2]&65535);
    unsigned height=op==0x64?head[4]>>16:(head[6]>>16)-(head[2]>>16);
    unsigned page=op==0x64?cc_tpage:(head[5]>>16);
    /* BEGIN bounded Main center-stat alignment (source metadata, not arbitrary text). */
    if(!mode&&ch>='0'&&ch<='9'&&(head[3]>>8)==0x34f614&&(page&511)==0x6d&&height==10&&width==(ch=='1'?6u:(ch=='0'||ch=='6'?7u:8u))&&n==(op==0x64?4u:9u)){
     int sx=(int16_t)head[2],sy=(int16_t)(head[2]>>16);
     if(sy>=89&&sy<=273){int c=(sy-89)/84,x=sx-16*c-(ch=='1'),y=sy-84*c;
      if((y==89||y==105)&&(x==338||x==346||x==354))stat_dx=-4-(ch=='1');
     }
    }
    /* END bounded Main center-stat alignment */
    if((width|(height<<8))<0x8000&&(unsigned)((page&31)-12)<2)for(unsigned z=mode?7:0;z<sizeof(words)/sizeof(words[0]);z++)if((words[z].uv!=0x2c6e||(int16_t)head[2]==42||head[2]==0x01300054)&&words[z].uv==(head[3]&65535)&&label_cluts[words[z].offset>>14]==(head[3]>>16)&&words[z].size==(width|(height<<8)|(((page&31)-12)<<15))){
      unsigned label_uv=words[z].uv;const char *label=label_pool+(words[z].offset&0x3fff);
      if(label_uv==0x202b&&(int16_t)head[2]>=240)label="Weapons";
      if(label_uv==0x23ac&&(int16_t)head[2]>=240)goto next_packet;
      if(cc_status_view==4&&label_uv==0x08cb)label=(label_pool+163);
      if(cc_status_view==4&&label_uv==0x08e0)goto next_packet;
      int label_x=(int16_t)head[2];
      if(label_uv==0x38e9)label_x-=4;
      int label_y=font_y((int16_t)head[2],(int16_t)(head[2]>>16));
      if(label_uv==0x2c6e){if(label_x!=42)goto next_packet;label_x-=6;}if((unsigned)(label_uv-0x2c46)<=0xb6)label_y-=2;
      if(label_uv==0x8fc0){if(runs->mode==8&&label_x==414)goto next_packet;label_y--;}
      if(runs->mode==8&&z>=sizeof(words)/sizeof(words[0])-2){unsigned sel=z==sizeof(words)/sizeof(words[0])-1;label_x=385-7*sel;label_y=160+24*sel;}
      if(cc_status_view==3&&(int16_t)head[2]<240){if(label_uv==0x202b||label_uv==0x205a)label_y-=3;if(label_uv==0x0883)label_y-=4;}
      if(!mode){
       if(z<7)label_y=0;
       if(label_uv==0x5508){label_x=374;label_y=0;}
       switch(label_uv){case 0x733c:label_x--;break;case 0x735b:label_x-=3;break;case 0x7376:label_x-=7;break;case 0x7397:label_x-=2;break;}

      }
      replacement=label;rx=label_x;ry=label_y;goto emit_label;
    }
   }

   int px=(int16_t)head[2],py=(int16_t)(head[2]>>16);
   if(mode==7&&ch&&(head[3]>>16)==0x34f6&&(cc_tpage&0x19f)==13&&px>=413&&px<=479&&py>=317&&py<=319){
    if(ch!='R')goto next_packet;
    replacement="Reorder";rx=413;ry=158;goto emit_label;
   }
   if(mode==6&&ch&&(head[3]>>16)==0x34f6&&px>=370&&px<=425&&py>=70&&py<=110){
    unsigned r=py<90?0:1;
    if(!(labels&(1u<<r))){labels|=1u<<r;replacement=r?"Load":"Save";rx=r?374:388;ry=r?45:31;goto emit_label;}
    goto next_packet;
   }
   if(!cc_status_view&&ch&&(head[3]>>16)==0x34f6&&px>=250&&py>=302&&py<400){
    unsigned row=(py-304+2)/16;
    if(row<6){if(!(labels&(1u<<row))){static const char*const t[]={"Status",(label_pool+15),"Equip.",(label_pool+167),(label_pool+153),"Save/Load"};
     labels|=1u<<row;replacement=(*(unsigned*)0x801f4110&~1u)==2?(row?"Allocate":"Use"):t[row];rx=303-9*row;ry=148+11*row;goto emit_label;}
     goto next_packet;}
   }
   if(mode==6&&(head[3]>>16)==0x34f6&&px>=428&&px<=456&&py>=244&&py<=246&&
      ((head[3]&65535)==0x2f78||(head[3]&65535)==0x3d1e||(head[3]&65535)==0x3f35||(head[3]&65535)==0x31ec)){
    if(!(labels&4)){labels|=4;replacement="Time";rx=428;ry=122;goto emit_label;}
    goto next_packet;
   }
   if(mode==6&&head[3]==0x34f6148b&&px>=500&&px<=550&&py==258){replacement="G";rx=px;ry=135;goto emit_label;goto next_packet;}
   if(mode<4&&(head[3]>>16)==0x34f6&&px>=107&&px<=135&&py>=382&&py<=384&&
      ((head[3]&65535)==0x2f78||(head[3]&65535)==0x3d1e||(head[3]&65535)==0x3f35||(head[3]&65535)==0x31ec)){
    if(!(labels&64)){labels|=64;replacement="Time";rx=107;ry=191;goto emit_label;}goto next_packet;
   }
   if(mode<4&&ch=='.'&&(head[3]>>16)==0x34f6&&(px==173||px==197)&&(py==384||py==389)){
    if(py==384){replacement=":";rx=px;ry=191;goto emit_label;}goto next_packet;
   }
   /* Native save-list clock colon is two period sprites. Reconstruct once. */
   if(mode==6&&ch=='.'&&(head[3]>>16)==0x34f6&&(px==494||px==518)&&(py==246||py==251)){
    if(py==246){replacement=":";rx=px;ry=122;goto emit_label;}
    goto next_packet;
   }
   if(ch>='0'&&ch<='9'&&(head[3]>>8)==0x34f601&&py>=70&&py<250){
    if(!mode&&px>=280)px=cc_main_hp_x(px,py);
    else if((mode==1||mode==3)&&px>=70&&px<165&&py<78)px=cc_main_hp_x(px+208,py)-208;
   }
   if(ch){onechar[0]=(char)ch;onechar[1]=0;replacement=onechar;rx=px+stat_dx;ry=font_y((int16_t)head[2],(int16_t)(head[2]>>16));goto emit_label;}
   else{int k=cc_packet(head+1,n,out+1);if(runs->mode==8&&op==0x2c&&n==9&&((head[2]==0x00c400f3&&head[3]==0x2c205600)||(head[2]==0x00dc00f3&&head[3]==0x2c205510))){for(int j=2;j<9;j+=2)out[j]=(out[j]&0xffff0000)|(uint16_t)(out[j]-11);}if(last)*last=(*last&0xff000000)|((uintptr_t)out&0xffffff);*out=((uint32_t)k<<24)|0xffffff;last=out;out+=k+1;}
   goto next_packet;
   emit_label:
   out=text_scale(out,replacement,rx,ry,color(head[1]),1);if(!out)return original;
  }
  next_packet:
  if(tag&0x800000)break;head=PTR(0x80000000|(tag&0x1fffff));
 }
 if(count>4096)return original;
 /* Diagnostic word0 is reserved, no longer written. */ /* Retired partial glyph counter; bounds/ownership diagnostics retained. */PTR(CC_DIAG)[1]=(uintptr_t)out-(uintptr_t)first;
 return last?first:original;
}
__asm__(".section .text.entry,\"ax\",@progbits\n"
".set noreorder\n.globl cc_draw\ncc_draw:\n"
"addiu $sp,$sp,-24\nsw $ra,20($sp)\nsw $gp,16($sp)\n"
"move $a1,$s1\njal cc_draw_impl\nnop\nlw $gp,16($sp)\nmove $a0,$v0\nbeq $v0,$zero,1f\nnop\njal 0x800125a4\nnop\n1:\nlw $ra,20($sp)\nnop\njr $ra\naddiu $sp,$sp,24\n");
/* Status loads large model assets; release transient main-menu GPU packets
 * after drain rather than competing with the game's native resource heap. */
static __attribute__((noinline)) void cc_release_packets(void){
 rebuilding=1;suspend_packets=1;prepared_ot[0]=prepared_ot[1]=0;
 ((void(*)(int))0x80011fb0)(0);
 if(scratch){((void(*)(void*))0x8003d504)(scratch);scratch=0;PTR(CC_DIAG)[2]=0;}
}
void cc_saveload_init(void){
 cc_release_packets();((void(*)(void))0x801ea648)();
 *(volatile uint16_t*)0x8007eeea=224;*(volatile uint16_t*)0x80082f7a=224;
 *(volatile uint8_t*)0x8007eef4=0;*(volatile uint8_t*)0x80082f84=0;
 suspend_packets=0;cc_status_view=6;
}
void cc_status_prepare_ot(void){
 rebuilding=1;prepared_ot[0]=prepared_ot[1]=0;
 ((void(*)(int))0x80011fb0)(0);
 uint32_t base=*PTR(0x801f405c), slot=base==0x8007ee88?0:1;
 suspend_packets=0;cc_status_view=1;bank=slot;
 uint32_t *source=PTR(base+0x86c);
 if(base!=0x8007ee88&&base!=0x80082f18)return;
 uint32_t *p=cc_draw_impl(source,1);
 if(p!=source){prepared_ot[0]=prepared_ot[1]=p;rebuilding=0;}
 suspend_packets=1;
}
void cc_status_submit(uint32_t *source){
 if(rebuilding)return;
 if((uintptr_t)source!=0x8007f6f4&&(uintptr_t)source!=0x80083784){((void(*)(uint32_t*))0x800125a4)(source);return;}
 unsigned slot=(uintptr_t)source==0x8007f6f4?0:1;
 uint32_t *p=prepared_ot[slot];
 if(p)((void(*)(uint32_t*))0x800125a4)(p);
}
__asm__(".section .text\n.set noreorder\n.globl cc_status_publish\ncc_status_publish:\n"
"addiu $sp,$sp,-24\nsw $ra,20($sp)\nsw $gp,16($sp)\n"
"jal cc_status_prepare_ot\nnop\nlw $gp,16($sp)\nlw $ra,20($sp)\naddiu $sp,$sp,24\n"
"lui $v1,0x801f\nsw $s1,0x31ac($v1)\n1: lw $v0,0x31ac($v1)\nnop\nbnez $v0,1b\nnop\n"
"j 0x801d3ee4\nnop\n");

/* Native SaveLoad caches lower prompts by reducing draw clip height. */
void *cc_putdrawenv(void *source){
 static uint32_t copies[2][23];static unsigned slot;
 if(cc_status_view!=6){((void*(*)(void*))0x80012614)(source);return source;}
 uint32_t *copy=copies[(slot++)&1],*in=source;
 for(unsigned i=0;i<23;i++)copy[i]=in[i];
 int16_t *v=(int16_t*)copy;v[1]>>=1;v[3]>>=1;v[5]>>=1;
 ((void*(*)(void*))0x80012614)(copy);return source;
}
__attribute__((used,noinline)) void cc_shared_init(uintptr_t target,unsigned mode){if(!mode||mode==4)cc_release_packets();((void(*)(void))target)();suspend_packets=0;cc_status_view=mode;if(!mode)bank=0;}
__asm__(".section .text\n.set noreorder\n"
".globl cc_allocate_init\ncc_allocate_init:\nlui $a0,32798\naddiu $a0,$a0,-1932\nj cc_shared_init\naddiu $a1,$zero,7\n"
".globl cc_elements_init\ncc_elements_init:\nlui $a0,32798\naddiu $a0,$a0,-9112\nj cc_shared_init\naddiu $a1,$zero,2\n"
".globl cc_equip_init\ncc_equip_init:\nlui $a0,32798\naddiu $a0,$a0,21480\nj cc_shared_init\naddiu $a1,$zero,3\n"
".globl cc_main_init\ncc_main_init:\nlui $a0,32798\naddiu $a0,$a0,-27600\nj cc_shared_init\naddiu $a1,$zero,0\n"
".globl cc_items_init\ncc_items_init:\nlui $a0,32798\naddiu $a0,$a0,29740\nj cc_shared_init\naddiu $a1,$zero,4\n"
);
__attribute__((used,noinline)) void cc_shared_prepare(uintptr_t target){cc_release_packets();((void(*)(void))target)();}
__asm__(".section .text\n.set noreorder\n"
".globl cc_status_prepare\ncc_status_prepare:\nlui $a0,32798\nj cc_shared_prepare\naddiu $a0,$a0,-16004\n"
".globl cc_allocate_prepare\ncc_allocate_prepare:\nlui $a0,32798\nj cc_shared_prepare\naddiu $a0,$a0,-2288\n"
".globl cc_elements_prepare\ncc_elements_prepare:\nlui $a0,32798\nj cc_shared_prepare\naddiu $a0,$a0,-9364\n"
".globl cc_equip_prepare\ncc_equip_prepare:\nlui $a0,32798\nj cc_shared_prepare\naddiu $a0,$a0,21272\n"
);
