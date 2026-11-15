#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>
#include <assert.h>
#include "libretro.h"
#include "swap.h"
static bool ejected;static unsigned index_,count=1;static int fail,steps;
static bool eject(bool e){steps++;if(fail==1)return false;ejected=e;return true;}
static bool state(void){return ejected;}
static unsigned indexfn(void){return index_;}
static unsigned num(void){return count;}
static bool indexset(unsigned i){steps++;if(fail==3)return false;index_=i;return true;}
static bool replace(unsigned i,const struct retro_game_info*p){steps++;assert(ejected&&i==0&&p&&p->path);return fail!=2;}
static void reset(void){swap_phase=0;swap_frame=10;swap_path="synthetic";ejected=false;index_=0;count=1;fail=steps=0;swap_registered=0;struct retro_disk_control_callback c={eject,state,indexfn,indexset,num,replace,0};assert(swap_register(&c));}
int main(void){
 reset();for(int i=0;i<100;i++)assert(!swap_step(i));assert(swap_phase==3&&!ejected&&steps==4);
 reset();swap_registered=0;assert(swap_step(10)==63);
 reset();index_=1;assert(swap_step(10)==64&&steps==0);
 reset();ejected=true;assert(swap_step(10)==64);
 reset();fail=1;assert(swap_step(10)==65);
 reset();assert(!swap_step(10));fail=2;assert(swap_step(11)==67&&ejected);
 reset();assert(!swap_step(10));fail=3;assert(swap_step(11)==68&&ejected);
 reset();assert(!swap_step(10));assert(!swap_step(11));fail=1;assert(swap_step(70)==69&&ejected);
 reset();assert(!swap_step(10));count=2;assert(swap_step(11)==66);
 unsetenv("CC_SWAP_FRAME");unsetenv("CC_SWAP_PATH");assert(!swap_config(100));setenv("CC_SWAP_PATH","synthetic",1);assert(swap_config(100)==60);
 setenv("CC_SWAP_FRAME","-1",1);assert(swap_config(100)==61);setenv("CC_SWAP_FRAME","40",1);assert(swap_config(100)==61);setenv("CC_SWAP_FRAME","0junk",1);assert(swap_config(100)==61);setenv("CC_SWAP_FRAME","0",1);assert(swap_config(100)==62);
 puts("PASS standard callback sequence + 12 failure/configuration cases; no emulator");
}
