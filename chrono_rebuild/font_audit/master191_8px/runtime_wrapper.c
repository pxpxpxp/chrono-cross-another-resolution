#include "../items_helper191/renderer.h"
unsigned render(const uint16_t*font,const unsigned char*advance,const char*s,unsigned ratio,uint32_t*out,unsigned words){struct hr_context c={.out=out,.limit=out+words,.font=font,.advance=advance};if(!hr_text(&c,s,0,0,0xffffff,1,ratio))return 0;return c.out-out;}
