from pathlib import Path
p=Path(__file__).resolve().parent
src=p.parent/'items_helper192'
out=p/'linked';out.mkdir(exist_ok=True)
for f in src.glob('*.h'): (out/f.name).write_bytes(f.read_bytes())
h=(p/'single.h').read_text().replace('../items_helper192/','')
(out/'single.h').write_text(h)
s=(src/'helper.c').read_text().replace('static struct sf_plan*status_frame;','#include "single.h"\nstatic struct sf_plan*status_frame;')
s=s.replace('union shared_type {','union shared_type {struct ms_plan single;')
s=s.replace('#define wrap shared->w','#define single shared->single\n#define wrap shared->w')
s=s.replace('if(!mode){ng_reset(grid);','if(!mode){ms_reset(&single);ng_reset(grid);')
s=s.replace('return ready|(lower->ready?', '''/* Bit1 is RESERVED proof from caller: full inherited draw clip and offset,
 never inferred from profile scan. Not supplied by current production caller. */
 if(profile_ok&2){const struct ms_clip clip={250,21,507,117,0,0,1};ms_prepare(&single,cards,wide,grid,&clip,1,wide_metric,0);}
 return (single.ready?32:0)|ready|(lower->ready?''')
s=s.replace('if(mc_text(cards,s,x,y,&x,&y,&ratio,wide->ready))','if((single.ready&&ms_text(&single,cards,s,x,y,&x,&y,&ratio))||mc_text(cards,s,x,y,&x,&y,&ratio,wide->ready))')
s=s.replace('void helper_border(', 'int helper_border(')
s=s.replace('if(!current_mode&&wide->ready){wc_move', 'if(!current_mode&&single.ready){int a=ms_frame(&single,wide,(uintptr_t)in,out,n);if(a<0)return 0;int b=ms_art(&single,cards,grid,(uintptr_t)in,out,n);if(b<0)return 0;}\n else if(!current_mode&&wide->ready){wc_move')
s=s.replace('if(!current_mode&&cards->ready&&n==9)', 'if(!current_mode&&!single.ready&&cards->ready&&n==9)')
# only void returns in border
start=s.index('int helper_border(');end=s.index('#ifndef CC_HOST_TEST',start)
b=s[start:end].replace('return;','return 1;');b=b.rsplit('}',1)[0]+'return 1;\n}\n'
s=s[:start]+b+s[end:]
(out/'helper.c').write_text(s)
(out/'helper.ld').write_bytes((src/'helper.ld').read_bytes())
