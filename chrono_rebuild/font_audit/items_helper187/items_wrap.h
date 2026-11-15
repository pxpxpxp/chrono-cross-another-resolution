/* Isolated bounded Items description proposal; no guest strings/font copied here. */
#ifndef CC_ITEMS_WRAP_H
#define CC_ITEMS_WRAP_H
#include <stdint.h>
#define IW_ROWS 4
#define IW_CHARS 40
#define IW_INPUT 128
struct items_wrap {char joined[IW_INPUT],line[IW_ROWS][IW_CHARS];unsigned rows;};
/* Wrap in destination pixels with the same fixed rounded per-glyph advance
 * as renderer140; source callback returns native font metrics. */
static int iw_wrap(struct items_wrap*w,unsigned (*advance)(unsigned),unsigned width){
 unsigned i=0,row=0,col=0,pen=0;w->rows=0;
 while(i<IW_INPUT&&w->joined[i]){
  unsigned start=i,n=0,word=0;
  while(i<IW_INPUT&&w->joined[i]&&w->joined[i]!=' '){unsigned a=advance((unsigned char)w->joined[i]);if(!a||a>11)return 0;word+=(a*8+2)/5;i++;n++;}
  if(i==IW_INPUT||!n||n>=IW_CHARS||word>width)return 0;
  unsigned gap=col?advance(' '):0;if(col&&(!gap||gap>11))return 0;gap=(gap*8+2)/5;
  if(col&&(col+1+n>=IW_CHARS||pen+gap+word>width)){w->line[row][col]=0;if(++row==IW_ROWS)return 0;col=0;pen=0;gap=0;}
  if(col)w->line[row][col++]=' ';
  for(unsigned j=0;j<n;j++)w->line[row][col++]=w->joined[start+j];
  pen+=gap+word;
  if(i<IW_INPUT&&w->joined[i]==' '){i++;if(i==IW_INPUT||w->joined[i]==' '||!w->joined[i])return 0;}
 }
 if(i==IW_INPUT||!col)return 0;w->line[row][col]=0;w->rows=row+1;return 1;
}
#endif
