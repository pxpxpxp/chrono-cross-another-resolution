#include <assert.h>
#include <stdint.h>
#include <stdio.h>
static unsigned modal;
#define CC_PARTY
#define CC_ALLOCATE_MODAL modal
#include "menu_transform.h"
static uint32_t xy(int x,int y){return (uint16_t)x|((uint32_t)(uint16_t)y<<16);}
int main(void){
 for(int choice=0;choice<3;choice++){
  int y=366+18*choice;uint32_t p[]={0x203434b4,xy(257,y),xy(257,y+12),xy(280,y+6)},o[16];
  cc_status_view=7;modal=4;assert(cc_packet(p,4,o)==4);
  for(int i=1;i<4;i++)assert((int16_t)(o[i]>>16)==((int16_t)(p[i]>>16)/2)+choice-2);
  modal=0;cc_packet(p,4,o);assert((int16_t)(o[1]>>16)==y/2);
  modal=4;cc_status_view=2;cc_packet(p,4,o);assert((int16_t)(o[1]>>16)==y/2);
  cc_status_view=7;p[2]++;cc_packet(p,4,o);assert((int16_t)(o[1]>>16)==y/2);
 }
 puts("Reorder cursor exact geometry/choice scope PASS");
}
