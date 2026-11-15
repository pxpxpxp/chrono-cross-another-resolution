/* Conservative packet-order contract for future Items reflow.
 * Host-tested proposal, not integrated into active128. */
#ifndef CC_ITEMS_GROUP_GUARD_H
#define CC_ITEMS_GROUP_GUARD_H
struct iw_group {unsigned state,count;};
/* state0=not begun,1=contiguous description,2=closed,3=invalid.
 * Caller must classify every nonempty packet, including GPU state commands.
 * Zero-length OT links do not draw and are skipped. Unknown packets count as
 * non-description. This deliberately rejects even redundant GPU commands. */
static void iw_group_add(struct iw_group*g,int description){
 if(description){if(g->state==2||g->count==320)g->state=3;
  if(g->state!=3){g->state=1;g->count++;}}
 else if(g->state==1)g->state=2;
}
static int iw_group_ok(const struct iw_group*g){return g->count&&g->state!=3;}
#endif
