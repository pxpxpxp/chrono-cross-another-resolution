#define _GNU_SOURCE
#include <sys/stat.h>
#include <unistd.h>
#include <limits.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <stdint.h>
#include <dlfcn.h>
#include <string.h>
#include "libretro.h"
/* Fail explicitly rather than treating disk-full/truncated evidence as success. */
static size_t checked_write(const void*p,size_t z,size_t n,FILE*f){if(!f){perror("output open");exit(20);}size_t got=fwrite(p,z,n,f);if(got!=n){perror("output write");exit(21);}return got;}
static int checked_close(FILE*f){if(!f||fclose(f)){perror("output close");exit(22);}return 0;}
#define fwrite checked_write
#define fclose checked_close
#include "field_navigation.h"
static int events[256][3],event_count;static int start_frame=-1, cross_frame=-1;static int frame;static unsigned fmt;static const char *dir="/tmp/chrono_runtime";
/* Opt-in disposable second-card QA only. Never mutate guest RAM/hooks. */
static char card2_dir[PATH_MAX];
static int card2_setup(void){
 const char *d=getenv("CC_TEST_CARD2_DIR");char root[PATH_MAX],resolved[PATH_MAX],path[PATH_MAX];struct stat st;
 if(!d||!getenv("CC_TEST_MEMCARD1")||getenv("CC_GAMEHOOK")||getenv("CC_RAM_FIXTURE")){fprintf(stderr,"card2 requires explicit disposable directory/card1 mode; guest hooks/fixtures forbidden\n");return 40;}
 if(!realpath("chrono_private/card2_runs",root)||!realpath(d,resolved)||strcmp(d,resolved)||strncmp(resolved,root,strlen(root))||resolved[strlen(root)]!='/')return 41;
 if(lstat(d,&st)||!S_ISDIR(st.st_mode)||st.st_uid!=geteuid()||(st.st_mode&077)!=0)return 42;
 if(snprintf(path,sizeof(path),"%s/pcsx-card2.mcd",d)>=(int)sizeof(path))return 43;
 int fd=open(path,O_RDONLY|O_NOFOLLOW);if(fd<0)return 44;
 unsigned char sig[2];int ok=!fstat(fd,&st)&&S_ISREG(st.st_mode)&&st.st_uid==geteuid()&&st.st_nlink==1&&st.st_size==131072&&(st.st_mode&077)==0&&read(fd,sig,2)==2&&sig[0]=='M'&&sig[1]=='C';close(fd);if(!ok)return 45;
 if(strlen(d)>=sizeof(card2_dir))return 46;strcpy(card2_dir,d);fprintf(stderr,"DISPOSABLE CARD2 shared path %s\n",path);return 0;
}
static bool env(unsigned cmd,void*d){switch(cmd){case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:*(const char**)d=dir;return true;case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:*(const char**)d=card2_dir;return true;case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:fmt=*(unsigned*)d;return true;case RETRO_ENVIRONMENT_GET_CAN_DUPE:*(bool*)d=true;return true;case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:*(bool*)d=false;return true;case RETRO_ENVIRONMENT_GET_VARIABLE:if(getenv("CC_TEST_MEMCARD1")&&!strcmp(((struct retro_variable*)d)->key,"pcsx_rearmed_memcard1")){((struct retro_variable*)d)->value="libretro";return true;}if(getenv("CC_TEST_MEMCARD1")&&!strcmp(((struct retro_variable*)d)->key,"pcsx_rearmed_memcard2")){((struct retro_variable*)d)->value="shared";return true;}if(!strcmp(((struct retro_variable*)d)->key,"pcsx_rearmed_drc")){((struct retro_variable*)d)->value="disabled";return true;}((struct retro_variable*)d)->value=NULL;return false;case RETRO_ENVIRONMENT_SET_VARIABLES:case RETRO_ENVIRONMENT_SET_INPUT_DESCRIPTORS:case RETRO_ENVIRONMENT_SET_CONTROLLER_INFO:return true;default:return false;}}
static void*last_video;static unsigned last_w,last_h;static size_t last_pitch;
static void video(const void*d,unsigned w,unsigned h,size_t pitch){if(d&&d!=last_video){last_video=realloc(last_video,pitch*h);memcpy(last_video,d,pitch*h);last_w=w;last_h=h;last_pitch=pitch;}if(!d||frame%(getenv("CC_CAPTURE_EVERY")?atoi(getenv("CC_CAPTURE_EVERY")):300))return; char path[100];snprintf(path,sizeof(path),"/tmp/chrono_runtime/frame_%06d.ppm",frame);FILE*f=fopen(path,"wb");fprintf(f,"P6\n%u %u\n255\n",w,h);for(unsigned y=0;y<h;y++)for(unsigned x=0;x<w;x++){unsigned char rgb[3];if(fmt==RETRO_PIXEL_FORMAT_XRGB8888){uint32_t v=((uint32_t*)((char*)d+y*pitch))[x];rgb[0]=v>>16;rgb[1]=v>>8;rgb[2]=v;}else{uint16_t v=((uint16_t*)((char*)d+y*pitch))[x];if(fmt==RETRO_PIXEL_FORMAT_RGB565){rgb[0]=(v>>11)*255/31;rgb[1]=((v>>5)&63)*255/63;}else{rgb[0]=((v>>10)&31)*255/31;rgb[1]=((v>>5)&31)*255/31;}rgb[2]=(v&31)*255/31;}fwrite(rgb,1,3,f);}fclose(f);fprintf(stderr,"capture %d %ux%u format%u\n",frame,w,h,fmt);}
static void audio(int16_t l,int16_t r){}static size_t batch(const int16_t*d,size_t n){return n;}static void poll(void){}static int16_t input(unsigned p,unsigned dev,unsigned idx,unsigned id){if(p||dev!=RETRO_DEVICE_JOYPAD)return 0; if(nav_count)return id<16?((nav_buttons>>id)&1):0; for(int e=0;e<event_count;e++)if((int)id==events[e][2]&&frame>=events[e][0]&&frame<events[e][0]+events[e][1])return 1; if(event_count&&frame>=(getenv("CC_INPUT_STOP")?atoi(getenv("CC_INPUT_STOP")):3300))return 0; if(id==RETRO_DEVICE_ID_JOYPAD_START && start_frame>=0 && frame>=start_frame && (frame-start_frame)%120<10)return 1; if(id==RETRO_DEVICE_ID_JOYPAD_B && cross_frame>=0 && frame>=cross_frame && (frame-cross_frame)%120<10)return 1; return 0;}
/* Explicit synthetic fixture for disposable emulator QA, never a release edit. */
static int apply_fixture(uint8_t*r,const char*path){
 unsigned row[256][4],n=0;char line[256],extra;FILE*f=fopen(path,"r");if(!f||!r)return 30;
 while(fgets(line,sizeof(line),f)){if(line[0]=='#'||line[0]=='\n')continue;
  if(n==256||sscanf(line,"%x %x %x %x %c",&row[n][0],&row[n][1],&row[n][2],&row[n][3],&extra)!=4){fclose(f);return 31;}
  unsigned a=row[n][0],w=row[n][1];if((w!=1&&w!=2&&w!=4)||a>0x200000-w){fclose(f);return 32;}
  uint32_t value=0;for(unsigned j=0;j<w;j++)value|=(uint32_t)r[a+j]<<(8*j);
  if(value!=row[n][2]||(w<4&&row[n][3]>((1u<<(8*w))-1))){fprintf(stderr,"fixture mismatch %x\n",a);fclose(f);return 33;}n++;
 }
 fclose(f);for(unsigned i=0;i<n;i++)for(unsigned j=0;j<row[i][1];j++)r[row[i][0]+j]=row[i][3]>>(8*j);
 fprintf(stderr,"SYNTHETIC RAM FIXTURE applied %u guarded fields: %s\n",n,path);return 0;
}
#define LOAD(t,n) t n=dlsym(lib,#n)
int main(int argc,char**argv){int safety=card2_setup();if(safety)return safety;if(argc<4)return 2;nav_init();if(argc>4)start_frame=atoi(argv[4]);if(argc>5)cross_frame=atoi(argv[5]);if(argc>6){FILE*f=fopen(argv[6],"r");if(!f)return 11;char line[256],extra;unsigned ln=0;while(fgets(line,sizeof(line),f)){ln++;if(line[0]=='#'||line[0]=='\n')continue;if(event_count>=256||sscanf(line,"%d %d %d %c",&events[event_count][0],&events[event_count][1],&events[event_count][2],&extra)!=3||events[event_count][0]<0||events[event_count][1]<=0||events[event_count][2]<0||events[event_count][2]>15){fprintf(stderr,"invalid event row %u\n",ln);fclose(f);return 12;}event_count++;}fclose(f);}void*lib=dlopen(argv[1],RTLD_NOW);if(!lib){puts(dlerror());return 3;}typedef void(*cbset)(void*);LOAD(cbset,retro_set_environment);LOAD(cbset,retro_set_video_refresh);LOAD(cbset,retro_set_audio_sample);LOAD(cbset,retro_set_audio_sample_batch);LOAD(cbset,retro_set_input_poll);LOAD(cbset,retro_set_input_state);typedef void(*fn)(void);LOAD(fn,retro_init);LOAD(fn,retro_run);LOAD(fn,retro_deinit);typedef bool(*loadfn)(const struct retro_game_info*);LOAD(loadfn,retro_load_game);retro_set_environment(env);retro_set_video_refresh(video);retro_set_audio_sample(audio);retro_set_audio_sample_batch(batch);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();struct retro_game_info info={.path=argv[2]};if(!retro_load_game(&info))return 4;typedef void*(*earlymem)(unsigned);earlymem getram=dlsym(lib,"retro_get_memory_data");int injected=0;
if(getenv("CC_TEST_MEMCARD1")){size_t(*ms)(unsigned)=dlsym(lib,"retro_get_memory_size");void*mc=getram(RETRO_MEMORY_SAVE_RAM);size_t mz=ms(RETRO_MEMORY_SAVE_RAM);fprintf(stderr,"DISPOSABLE CARD1 bytes=%zu signature=%02x%02x\n",mz,mc?((unsigned char*)mc)[0]:0,mc?((unsigned char*)mc)[1]:0);if(!mc||mz!=131072)return 35;}
if(getenv("CC_LOAD_STATE")){FILE*f=fopen(getenv("CC_LOAD_STATE"),"rb");if(!f)return 12;fseek(f,0,SEEK_END);size_t z=ftell(f);rewind(f);void*b=malloc(z);if(fread(b,1,z,f)!=z){fprintf(stderr,"truncated state\n");return 23;}fclose(f);bool(*load)(const void*,size_t)=dlsym(lib,"retro_unserialize");if(!load(b,z))return 13;free(b);}
if(getenv("CC_RAM_FIXTURE")){if(!getenv("CC_LOAD_STATE"))return 34;int rc=apply_fixture(getram(RETRO_MEMORY_SYSTEM_RAM),getenv("CC_RAM_FIXTURE"));if(rc)return rc;}

/* Disposable QA card persistence, separate from emulator snapshots. Never overwrite. */
if(getenv("CC_TEST_CARD_IN")||getenv("CC_TEST_CARD_OUT")){
 if(!getenv("CC_TEST_MEMCARD1")){fprintf(stderr,"card persistence requires disposable test mode\n");return 36;}
 if(getenv("CC_TEST_CARD_IN")){
  unsigned char card[131072]; FILE*f=fopen(getenv("CC_TEST_CARD_IN"),"rb");
  if(!f)return 37; size_t n=fread(card,1,sizeof(card),f); int extra=fgetc(f); fclose(f);
  if(n!=sizeof(card)||extra!=EOF||card[0]!='M'||card[1]!='C'){fprintf(stderr,"invalid disposable card image\n");return 38;}
  memcpy(getram(RETRO_MEMORY_SAVE_RAM),card,sizeof(card));
  fprintf(stderr,"DISPOSABLE CARD1 imported exactly 131072 bytes\n");
 }
}
for(frame=0;frame<atoi(argv[3]);frame++){
 unsigned char*r=getram(RETRO_MEMORY_SYSTEM_RAM);
 nav_step(r);
 if(frame>=3300 && getenv("CC_GAMEHOOK") && r && *(uint32_t*)(r+0x1d2cfc)==0x0c004969){
  if(!injected){
   int clean=1;for(int k=0x150000;k<0x174000;k++)if(r[k])clean=0;
   if(!clean){fprintf(stderr,"HOOK scratch not clean at frame%d\n",frame);return 9;}
   FILE*f=fopen("/tmp/chrono_hook.bin","rb");if(!f)return 10;
   size_t n=fread(r+0x170000,1,16384,f);fclose(f);
   *(uint32_t*)(r+0xa9504)=0x0c05c020;
   fprintf(stderr,"HOOK installed %zu bytes frame%d\n",n,frame);injected=1;
  }
  *(uint32_t*)(r+0x1d2cfc)=0x0c05c000;
 }
 if(injected && *(uint32_t*)(r+0x1d2cfc)==0x0c05c000){for(int j=0;j<2;j++){unsigned a=j?0x82f18:0x7ee88;*(uint16_t*)(r+a+6)=224;*(uint16_t*)(r+a+0x62)=224;r[a+0x6c]=0;}}
 retro_run();
 if(getenv("CC_CARD_TRACE")&&r&&frame%16==0){fprintf(stderr,"CARDTRACE f=%d irq=%u status=%u/%u handler=%08x sectors=%u flags=%u/%u/%u/%u\n",frame,*(uint32_t*)(r+0x74bc),r[0x7568],r[0x7569],*(uint32_t*)(r+0x7528),*(uint32_t*)(r+0x9f58),*(uint32_t*)(r+0x1f44d0),*(uint32_t*)(r+0x1f44d4),*(uint32_t*)(r+0x1f44d8),*(uint32_t*)(r+0x1f44dc));}
 }
if(getenv("CC_SAVE_STATE")){size_t(*sz)(void)=dlsym(lib,"retro_serialize_size");bool(*save)(void*,size_t)=dlsym(lib,"retro_serialize");size_t z=sz();void*b=malloc(z);if(!save(b,z))return 14;FILE*f=fopen(getenv("CC_SAVE_STATE"),"wb");fwrite(b,1,z,f);fclose(f);free(b);}
if(getenv("CC_TEST_CARD_OUT")){
 FILE*f=fopen(getenv("CC_TEST_CARD_OUT"),"wbx");
 if(!f){perror("disposable card exclusive output");return 39;}
 fwrite(getram(RETRO_MEMORY_SAVE_RAM),1,131072,f);fclose(f);
 fprintf(stderr,"DISPOSABLE CARD1 exported exactly 131072 bytes (new file)\n");
}
frame=0;if(last_video)video(last_video,last_w,last_h,last_pitch);
typedef void*(*memfn)(unsigned);typedef size_t(*sizefn)(unsigned);LOAD(memfn,retro_get_memory_data);LOAD(sizefn,retro_get_memory_size);void*ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);size_t size=retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM);if(ram&&size){FILE*f=fopen("/tmp/chrono_runtime/ram.bin","wb");fwrite(ram,1,size,f);fclose(f);}fn dump=dlsym(lib,"cc_dump_vram");if(dump)dump();retro_deinit();return 0;}
