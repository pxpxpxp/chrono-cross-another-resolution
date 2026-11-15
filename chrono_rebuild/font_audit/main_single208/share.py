from pathlib import Path
p=Path(__file__).resolve().parent;d=p/'linked'
f=d/'helper.c';s=f.read_text();s=s.replace('ms_prepare(&single,cards,wide,grid,&clip,1,wide_metric,0);','''if(ms_prepare(&single,cards,wide,grid,&clip,1,wide_metric,0))for(unsigned f=0;f<6;f++){cards->card[0].stats.f[f].label_x=single.lx[f]-208;for(unsigned j=0;j<cards->card[0].stats.f[f].count;j++)cards->card[0].stats.f[f].digit[j].dx=single.dx[f][j]-208;}''')
s=s.replace('(single.ready&&ms_text(&single,cards,s,x,y,&x,&y,&ratio))||mc_text(cards,s,x,y,&x,&y,&ratio,wide->ready)','mc_text(cards,s,x,y,&x,&y,&ratio,single.ready?2:wide->ready)')
s=s.replace('ms_frame(&single,wide,(uintptr_t)in,out,n)','wc_move(wide,(uintptr_t)in,out,n,1)').replace('wc_move(wide,(uintptr_t)in,out,n);','wc_move(wide,(uintptr_t)in,out,n,0);');s=s.replace('cards->card[0].stats.f[f]', '(*ms_stat(cards,f))');s=s.replace('#define stats shared->status.s','static struct sg_field*ms_stat(struct mc_plan*c,unsigned f){return &c->card[0].stats.f[f];}\n#define stats shared->status.s',1);f.write_text(s)
f=d/'main_cards.h';s=f.read_text();s=s.replace('(wide?22:23)+42*c','(wide==2?24:wide?22:23)+42*c').replace('*nx=dx+out;*ny=35+42*c;*role=wide?11:9;','*nx=dx+out+(wide==2&&hp_equal(s,"INNATE")?40:0);*ny=(wide==2?44:35)+42*c;*role=wide==2?14:wide?11:9;').replace('(wide?43:44)+8*row+42*c','(wide==2?63+17*(f/2):(wide?43:44)+8*row+42*c)').replace('*role=wide?11:9;','*role=wide==2?14:wide?11:9;');f.write_text(s)
f=d/'wide_card.h';s=f.read_text();s=s.replace('uintptr_t id,uint32_t*out,unsigned n){if(!g->ready','uintptr_t id,uint32_t*out,unsigned n,unsigned single){if(!g->ready',1)
s=s.replace('if(out[2]!=(0x34f60000u|s->uv)', 'if(out[2]!=(0x34f60000u|s->uv)',1)
s=s.replace('((x+s->w)))return 0;', '((x+s->w)))return single?-1:0;',1) if False else s
needle='if(i==35){y++;b++;}'
new='''if(single){unsigned left=x<258?x:x<378?258+(x-258)*5/3:x+80;unsigned right=x+s->w;right=right<258?right:right<378?258+(right-258)*5/3:right+80;
 unsigned top,bottom;if(i==35){top=38;bottom=39;}else if((i>=16&&i<=20)||(i>=27&&i<=34)){top=y;bottom=b;}else{unsigned yy=s->y,bb=s->y+s->h;top=yy<=50?yy/2:yy>=116?112+(yy-116)/2:25+(yy-50)*87/66;bottom=bb<=50?bb/2:bb>=116?112+(bb-116)/2:25+(bb-50)*87/66;}
 if(c||left<250||right>506||top<21||bottom>116||right<=left||bottom<=top)return -1;out[1]=top<<16|left;out[3]=top<<16|right;out[5]=bottom<<16|left;out[7]=bottom<<16|right;return 1;}
 '''+needle
s=s.replace(needle,new)
s=s.replace('out[7]!=(b<<16|(x+s->w)))return 0;', 'out[7]!=(b<<16|(x+s->w)))return single?-1:0;',1)
f.write_text(s)
# Unused single.h ms_frame still calls no wc_move, compiler drops static funcs.
