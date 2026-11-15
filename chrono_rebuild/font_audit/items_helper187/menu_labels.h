#ifndef CC_MENU_LABELS169_H
#define CC_MENU_LABELS169_H
/* Exact current helper-call anchors BEFORE166's generic152+10*r adjustment.
 * No geometry writes: original underlines/connectors/cursor/arrow remain intact.
 * Character selection / UseAllocate state2/3 are deliberately excluded. */
static int ml169_match(unsigned state,unsigned ready,const char*s,int x,unsigned r){
 static const char words[]="Status\0Elements\0Equip.\0Items\0Customize\0Save/Load";static const unsigned char offset[]={0,7,16,23,29,39};
 return !state&&(ready==1||ready==3||ready==7)&&r<6&&x==303-9*(int)r&&mc_name_equal(s,words+offset[r]);
}
static int ml169(unsigned mode,unsigned state,unsigned ready,const char*s,int x,int y,unsigned scale,int*outy,unsigned*ratio){
 if(mode||scale!=1||(unsigned)y-148u>55)return 0;unsigned r=((unsigned)y-148u)/11;
 if(y!=148+11*(int)r||!ml169_match(state,ready,s,x,r))return 0;
 *outy=y-r;*ratio=10;return 1;
}
#endif
