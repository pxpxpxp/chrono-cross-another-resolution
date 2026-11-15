#include "single.h"
__attribute__((used)) int prepare(struct ms_plan*a,const struct mc_plan*b,const struct wc_plan*c,const struct ng_plan*d,const struct ms_clip*e,int f,sg_metric_fn g,void*h){return ms_prepare(a,b,c,d,e,f,g,h);}
__attribute__((used)) int text(const struct ms_plan*a,const struct mc_plan*b,const char*c,int d,int e,int*f,int*g,unsigned*h){return ms_text(a,b,c,d,e,f,g,h);}
__attribute__((used)) int frame(const struct ms_plan*a,const struct wc_plan*b,uintptr_t c,uint32_t*d,unsigned e){return ms_frame(a,b,c,d,e);}
__attribute__((used)) int art(const struct ms_plan*a,const struct mc_plan*b,const struct ng_plan*c,uintptr_t d,uint32_t*e,unsigned f){return ms_art(a,b,c,d,e,f);}
