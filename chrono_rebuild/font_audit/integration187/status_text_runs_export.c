#include "status_text_runs.h"
__attribute__((minsize)) int cc_profile_scan(struct cc_sr_context*c,const uint8_t*r,unsigned n,uint32_t h,unsigned mode){c->mode=mode;return cc_sr_scan(c,r,n,h);}

unsigned cc_alnum_glyph(unsigned uv){for(unsigned i=6;i<68;i++)if(cc_sr_meta_table[i].uv==uv)return (cc_sr_meta_table[i].packed&127);return 0;}
