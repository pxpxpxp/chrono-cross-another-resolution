#define _GNU_SOURCE
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#define keys old_keys
#define code_for old_code
#define run_x old_run
#define title_font old_font
#include "font_original.c"
#undef keys
#undef code_for
#undef run_x
#undef title_font
#include "title_font.c"
static U buf[8196],saved[8196];
static void check(U*p,unsigned capacity){
 memset(buf,0xa5,sizeof buf);U*last=0;memset(buf+capacity,0,12);U*a=old_font(p,buf,buf+capacity,&last);uintptr_t off=(uintptr_t)a;memcpy(saved,buf,sizeof buf);
 memset(buf,0xa5,sizeof buf);last=0;memset(buf+capacity,0,12);U*b=title_font(p,buf,buf+capacity,&last);assert(off==(uintptr_t)b);assert(!memcmp(buf,saved,sizeof buf));
}
int main(int argc,char**argv){assert(argc==2);void*r=mmap((void*)0x80000000,0x200000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);assert(r==(void*)0x80000000);FILE*f=fopen(argv[1],"rb");assert(f&&fread(r,1,0x200000,f)==0x200000);fclose(f);unsigned found=0;
 for(unsigned o=0;o<=0x1fffd8;o+=4){U*p=(U*)((char*)r+o);if(!old_code(p))continue;check(p,8192);check(p,4);check(p,80);found++;}
 U*p=(U*)((char*)r+0x1000);memset(p,0,40);p[0]=0x04ffffff;p[1]=0x64808080;p[2]=140|(332u<<16);p[3]=0x2c3c023a;p[4]=10|(16u<<16);uint16_t*g=(void*)0x80056880; /* actual native code40 offset8*22 */
 for(unsigned mask=0;mask<65536;mask++){for(int row=0;row<11;row++)g[row]=(uint16_t)mask;check(p,8192);}
 printf("PASS actual recognized packet candidates=%u; exhaustive65536 row masks; exact packets/cache/bounds\n",found);return 0;
}
