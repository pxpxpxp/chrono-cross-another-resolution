#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "field_navigation.h"
static unsigned char ram[2097152];
static void put16(unsigned a,unsigned n){ram[a]=n;ram[a+1]=n>>8;}
static void put32(unsigned a,unsigned n){put16(a,n);put16(a+2,n>>16);}
static void reset(void){memset(ram,0,sizeof(ram));nav_count=1;nav_index=0;nav_camera=-1;nav_scene=23;nav_stopped=0;nav_stall=0;nav_last_x=0;nav_last_z=0;put16(0x7e6e8,23);put32(0xe257c,0x80100000);put16(0xe3c6c,1);nav_points[0].x=0;nav_points[0].y=0;nav_points[0].z=0;}
int main(void){
 reset();nav_points[0].x=200;nav_step(ram);assert(nav_buttons==(1<<7));
 reset();nav_points[0].z=-200;nav_step(ram);assert(nav_buttons==(1<<5));
 reset();nav_points[0].x=-200;nav_points[0].z=200;nav_step(ram);assert(nav_buttons==((1<<6)|(1<<4)));
 reset();nav_step(ram);assert(nav_stopped&&nav_buttons==0);
 reset();put16(0x7e6e8,24);nav_step(ram);assert(nav_stopped&&nav_buttons==0);
 reset();nav_points[0].x=200;nav_step(ram);put16(0xe3c72,0x400);nav_step(ram);assert(nav_stopped&&nav_buttons==0);
 reset();nav_points[0].x=200;put16(0xe3c72,0xfa0);nav_step(ram);assert(!nav_stopped&&nav_buttons==(1<<7));
 reset();nav_points[0].x=1000;for(int i=0;i<242;i++)nav_step(ram);assert(nav_stopped&&nav_buttons==0);
 reset();put16(0x100000+0x278+0x3e,15000);nav_step(ram);assert(nav_stopped&&nav_buttons==0);
 puts("field navigation guard tests pass");
}
