#ifndef MC_NAMES162_H
#define MC_NAMES162_H
#include "main_cards.h"
#include "status_text_runs.h"
static const unsigned char mc_name_chars[]={34,34,61,33,63,38,48,49,50,51,52,53,54,55,56,57,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,58,40,41,47,39,34,46,44,45};
/* Uses original, completely scanned CLUT2c20/page8 glyph metadata only. cc_sr_add
 * has already checked each UV/dimension/rectangle and normalized its baseline.
 * Fixed native name origin is an intentional conservative gate: shifted/leading
 * space/custom unsupported cases fall back, never guess a missing first glyph. */
static int mc_names(struct mc_plan*g,const struct cc_sr_context*r,sg_metric_fn fn,void*ctx){
 if(!r||r->mode||r->failed||!r->count||r->count>CC_SR_GLYPHS||r->lines>3){g->failed=1;return 0;}
 unsigned used=0,mask=0;
 for(unsigned l=0;l<r->lines;l++){
  const struct cc_sr_line*s=&r->line[l];int d=s->y-50;if(d<0||d%84||d/84>2){g->failed=1;return 0;}unsigned c=d/84;
  if(s->x!=258+16*(int)c||(mask&(1u<<c))||!s->length||s->length>=24||s->text[s->length]){g->failed=1;return 0;}
  unsigned k=0,count=0;int last=-32768;
  for(unsigned i=0;i<r->count;i++)if(r->glyph[i].y==s->y){
   const struct cc_sr_glyph*q=&r->glyph[i];if(q->meta>=sizeof(mc_name_chars)||q->x<=last||q->x<s->x||q->x>=s->end_x||q->rgb!=s->rgb){g->failed=1;return 0;}
   while(k<s->length&&s->text[k]==' ')k++;
   if(k>=s->length||(unsigned char)s->text[k]!=mc_name_chars[q->meta]){g->failed=1;return 0;}
   k++;count++;last=q->x;
  }
  if(k!=s->length||!count||!mc_name(g,c,s->x,s->y,s->text,1,fn,ctx)){g->failed=1;return 0;}
  used+=count;mask|=1u<<c;
 }
 if(used!=r->count||mask!=g->mask){g->failed=1;return 0;}return 1;
}
#endif
