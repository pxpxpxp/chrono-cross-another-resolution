from pathlib import Path
p=Path('chrono_rebuild/font_audit/items_helper173/helper.c');s=p.read_text().replace('#include "native_grid.h"','#include "native_grid.h"\n#include "lower_main.h"\nstruct lower_context{struct lm_plan footer;struct lm_lines lines;int x[6],y[6],left[6];unsigned ready;};\nstatic struct lower_context*lower;')
s=s.replace('union shared_type shared;};','union shared_type shared;struct lower_context lower;};')
s=s.replace('shared=&tail->shared;','shared=&tail->shared;lower=&tail->lower;lower->ready=0;lm_reset(&lower->footer);lower->lines.failed=lower->lines.mask=0;')
s=s.replace('ng_add(grid,p,n,page,epoch,(uintptr_t)p);','lm_add(&lower->footer,p,n,page,epoch,(uintptr_t)p);lm_line_add(&lower->lines,p,n,page,(uintptr_t)p);ng_add(grid,p,n,page,epoch,(uintptr_t)p);')
metric='''static int lower_metric(void*v,unsigned c,struct lm_metric*m){unsigned k=encode(c);if(!k)return 0;unsigned a=advance(c);m->advance=(a*8+2)/5;m->lo=m->top=99;m->hi=m->bottom=0;if(c==' '){m->lo=m->top=0;return 1;}const uint16_t*g=(const uint16_t*)(0x800567d0+22*(k-32));for(unsigned y=0;y<11;y++){unsigned bits=g[y],x=0;while(x<11){if(!(bits&(0x8000>>x))){x++;continue;}unsigned first=x;while(x<11&&(bits&(0x8000>>x)))x++;int l=first*8/5,r=l+((x-first)*8+2)/5;if(l<m->lo)m->lo=l;if(r>m->hi)m->hi=r;if((int)y<m->top)m->top=y;if((int)y+1>m->bottom)m->bottom=y+1;}}return m->hi>m->lo;}\n'''
s=s.replace('unsigned helper_prepare(',metric+'unsigned helper_prepare(')
s=s.replace('if(ng_finish(grid,ready,1))return ready;','''if(ng_finish(grid,ready,1)){if(!*(volatile unsigned*)0x801f4110&&!lower->lines.failed&&lower->lines.mask==63&&lm_finish(&lower->footer,1,lower_metric,0)){unsigned i;for(i=0;i<6;i++)if(!lm_menu(i,lower_metric,0,&lower->x[i],&lower->y[i],&lower->left[i]))break;lower->ready=i==6;}return ready|(lower->ready?8:0);}''')
s=s.replace('int helper_text(struct hr_context*c,const char*s,int x,int y,unsigned rgb,unsigned scale,unsigned ratio){','''int helper_text(struct hr_context*c,const char*s,int x,int y,unsigned rgb,unsigned scale,unsigned ratio){
 if(!current_mode&&lower->ready&&scale==1&&lm_place(&lower->footer,s,x,y,&x,&y))return hr_text(c,s,x,y,rgb,1,8);''')
s=s.replace('y-=4;ratio=10;','if(lower->ready){x=lower->x[row];y=lower->y[row];ratio=8;}else{y-=4;ratio=10;}')
s=s.replace('void helper_border(const uint32_t*in,uint32_t*out,unsigned n){','''void helper_border(const uint32_t*in,uint32_t*out,unsigned n){
 if(!current_mode&&lower->ready){for(unsigned row=0;row<6;row++)lm_line_move(&lower->lines,(uintptr_t)in,out,n,row,lower->left[row]);
 if((uintptr_t)in==lower->footer.fixed_id[10]&&n==9&&(out[0]>>24)==0x2c&&out[2]==0x34f60054&&(out[4]>>16&511)==0x6d&&out[1]==(195u<<16|30)&&out[3]==(195u<<16|44)&&out[5]==(201u<<16|30)&&out[7]==(201u<<16|44))for(unsigned i=1;i<=7;i+=2)out[i]+=2u<<16;}
''')
p.write_text(s)
p=Path('chrono_rebuild/font_audit/integration173/party_hook.c');s=p.read_text();needle='   if(mode<4&&(head[3]>>16)==0x34f6&&px>=107';addition='''   if(!mode&&(cc_main_ready&8)){if(head[3]==0x34f6148b&&px==213&&py==400){replacement="G";rx=213;ry=200;goto emit_label;}if(head[3]==0x34f601d3&&px==68&&py==392){replacement="/";rx=68;ry=196;goto emit_label;}}
''';assert needle in s;s=s.replace(needle,addition+needle);p.write_text(s)
