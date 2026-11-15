#ifndef CC_STATUS_WIDE_TEXT_PLAN
#define CC_STATUS_WIDE_TEXT_PLAN
/* Pure guard for complete parsed Status name/profile assembly. No game bytes.
 * Caller must also validate complete frames, HP/stat/stamina rows and clip.
 * Returning true alone never authorizes transformation of a partial screen. */
static int sb_text_ready(const struct cc_sr_context*c,sg_metric_fn fn,void*ctx){
 if(!c||c->failed||c->lines!=8)return 0;unsigned mask=0;
 for(unsigned i=0;i<c->lines;i++){
  const struct cc_sr_line*l=&c->line[i];unsigned bit;
  if(l->x==50&&l->y==50)bit=1;
  else if(l->x==54&&l->y>=196&&l->y<=340&&(l->y-196)%24==0)bit=2u<<((l->y-196)/24);
  else return 0;
  if(mask&bit||!l->length||l->length>=CC_SR_CHARS||l->text[l->length])return 0;
  int pen=0,lo=999,hi=-1;
  for(unsigned j=0;j<l->length;j++){
   struct sg_metric m;
   if(!l->text[j]||!fn(ctx,(unsigned char)l->text[j],&m)||m.advance<=0||m.advance>24||m.lo<0||m.hi<m.lo||m.hi>m.advance)return 0;
   if(m.hi>m.lo){if(pen+m.lo<lo)lo=pen+m.lo;hi=pen+m.hi;}pen+=m.advance;
  }
  if(hi<lo||hi>188)return 0;mask|=bit;
 }
 return mask==255;
}
#endif
