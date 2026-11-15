/* Frontend-only, standard libretro disk control. No guest-memory edits. */
#include <errno.h>
#include <limits.h>
#include <sys/stat.h>
static struct retro_disk_control_callback swap_cb;
static const char *swap_path;
static int swap_frame=-1,swap_phase,swap_registered;
static unsigned swap_index,swap_count;
static int swap_config(int frames){
 const char *p=getenv("CC_SWAP_PATH"),*s=getenv("CC_SWAP_FRAME");
 if(!p&&!s)return 0;
 if(!p||!s||!*p||!*s)return 60;
 char *end;errno=0;long f=strtol(s,&end,10);
 if(errno||*end||f<0||f>INT_MAX-60||f+60>=frames)return 61;
 struct stat st;if(stat(p,&st)||!S_ISREG(st.st_mode)||st.st_size<=0)return 62;
 FILE *in=fopen(p,"rb");if(!in)return 62;fclose(in);
 swap_path=p;swap_frame=(int)f;return 0;
}
static bool swap_register(void *data){
 if(!data)return false;
 struct retro_disk_control_callback *c=data;
 if(!c->set_eject_state||!c->get_eject_state||!c->get_image_index||!c->set_image_index||!c->get_num_images||!c->replace_image_index)return false;
 swap_cb=*c;swap_registered=1;fprintf(stderr,"DISKSWAP registered standard interface\n");return true;
}
static int swap_step(int f){
 if(swap_frame<0)return 0;
 if(f==swap_frame){
  if(!swap_registered)return 63;
  swap_count=swap_cb.get_num_images();swap_index=swap_cb.get_image_index();
  if(!swap_count||swap_index>=swap_count||swap_cb.get_eject_state())return 64;
  if(!swap_cb.set_eject_state(true)||!swap_cb.get_eject_state())return 65;
  swap_phase=1;fprintf(stderr,"DISKSWAP frame=%d eject ok index=%u count=%u\n",f,swap_index,swap_count);
 }
 if(f==swap_frame+1){
  if(swap_phase!=1||!swap_cb.get_eject_state()||swap_cb.get_num_images()!=swap_count)return 66;
  struct retro_game_info info={.path=swap_path};
  if(!swap_cb.replace_image_index(swap_index,&info))return 67;
  fprintf(stderr,"DISKSWAP frame=%d replace ok path=%s\n",f,swap_path);
  if(!swap_cb.set_image_index(swap_index)||swap_cb.get_image_index()!=swap_index||!swap_cb.get_eject_state()||swap_cb.get_num_images()!=swap_count)return 68;
  swap_phase=2;fprintf(stderr,"DISKSWAP frame=%d index ok index=%u\n",f,swap_index);
 }
 if(f==swap_frame+60){
  if(swap_phase!=2||!swap_cb.get_eject_state()||!swap_cb.set_eject_state(false)||swap_cb.get_eject_state())return 69;
  swap_phase=3;fprintf(stderr,"DISKSWAP frame=%d close ok; native game outcome pending\n",f);
 }
 return 0;
}
