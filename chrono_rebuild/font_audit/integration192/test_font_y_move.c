#include <assert.h>
#include <stdio.h>
static unsigned cc_status_view,current_mode,modal;
#define CC_ALLOCATE_MODAL modal
int old_y(int x,int y){
 switch(cc_status_view){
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
int new_y(int x,int y){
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
int main(){unsigned n=0;for(modal=0;modal<6;modal++)for(current_mode=0;current_mode<9;current_mode++){cc_status_view=current_mode;for(int x=-1;x<=560;x++)for(int y=-1;y<=480;y++){assert(old_y(x,y)==new_y(x,y));n++;}}printf("%u exact coordinates pass\n",n);}
