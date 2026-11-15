 #include <math.h>
/* Research-only normal-controller waypoint driver. Never writes guest RAM. */
static struct { int x,y,z; } nav_points[1024];
static int nav_count,nav_index,nav_scene,nav_buttons,nav_stopped;
static int nav_tolerance=45;
static int nav_camera=-1;
static int nav_last_x,nav_last_z,nav_stall;
static unsigned nav_u16(const unsigned char*r,unsigned a){return r[a]|r[a+1]<<8;}
static unsigned nav_u32(const unsigned char*r,unsigned a){return nav_u16(r,a)|nav_u16(r,a+2)<<16;}
static void nav_init(void){
 const char*p=getenv("CC_NAV_PATH");if(!p)return;
 if(getenv("CC_NAV_TOLERANCE")){nav_tolerance=atoi(getenv("CC_NAV_TOLERANCE"));if(nav_tolerance<16||nav_tolerance>100)exit(44);}
 if(!getenv("CC_NAV_SCENE")){fprintf(stderr,"NAV requires explicit scene\n");exit(40);}nav_scene=atoi(getenv("CC_NAV_SCENE"));
 FILE*f=fopen(p,"r");if(!f)exit(41);char line[160],extra;
 while(fgets(line,sizeof(line),f)){
  if(line[0]=='#'||line[0]=='\n')continue;
  if(nav_count>=1024||sscanf(line,"%d %d %d %c",&nav_points[nav_count].x,&nav_points[nav_count].y,&nav_points[nav_count].z,&extra)!=3)exit(42);
  nav_count++;
 }fclose(f);if(!nav_count)exit(43);
}
static void nav_step(const unsigned char*r){
 nav_buttons=0;if(!nav_count||nav_stopped)return;
 if(!r||nav_u16(r,0x7e6e8)!=(unsigned)nav_scene){fprintf(stderr,"NAV stopped: scene changed\n");nav_stopped=1;return;}
 int camera=nav_u16(r,0xe3c72)&4095;
 if(nav_camera>=0){int delta=(camera-nav_camera+2048)&4095;delta-=2048;if(abs(delta)>128){fprintf(stderr,"NAV stopped: abrupt camera change\n");nav_stopped=1;return;}}
 nav_camera=camera;
 unsigned base=nav_u32(r,0xe257c)&0x1fffff;int idx=(int16_t)nav_u16(r,0xe3c6c);unsigned a=base+idx*0x278;
 if(idx<0||idx>63||a>0x1ffdb8){fprintf(stderr,"NAV invalid actor\n");nav_stopped=1;return;}
 int x=(int16_t)nav_u16(r,a+0x3e),y=(int16_t)nav_u16(r,a+0x42),z=(int16_t)nav_u16(r,a+0x46);
 if(abs(x)>12000||abs(z)>12000||abs(y)>5000){fprintf(stderr,"NAV stopped: coordinate guard\n");nav_stopped=1;return;}
 int dx=nav_points[nav_index].x-x,dz=nav_points[nav_index].z-z,dy=nav_points[nav_index].y-y;
 if(abs(dx)<=nav_tolerance&&abs(dz)<=nav_tolerance&&abs(dy)<=120){
  fprintf(stderr,"NAV reached %d at %d,%d,%d\n",nav_index,x,y,z);
  if(++nav_index==nav_count){nav_stopped=1;fprintf(stderr,"NAV complete\n");return;}
  dx=nav_points[nav_index].x-x;dz=nav_points[nav_index].z-z;
 }
 if(abs(x-nav_last_x)+abs(z-nav_last_z)<2)nav_stall++;else nav_stall=0;
 nav_last_x=x;nav_last_z=z;
 if(nav_stall>240){fprintf(stderr,"NAV stopped: no movement at %d,%d,%d target%d\n",x,y,z,nav_index);nav_stopped=1;return;}
 /* Native world heading = (digital heading + camera offset) & 4095. */
 static const int pads[8]={1<<7,(1<<7)|(1<<5),1<<5,(1<<6)|(1<<5),1<<6,(1<<6)|(1<<4),1<<4,(1<<7)|(1<<4)};
 double best=-1e30;int selected=0;
 for(int k=0;k<8;k++){double angle=((k*512+camera)&4095)*(6.283185307179586/4096.0);double score=dx*cos(angle)-dz*sin(angle);if(score>best){best=score;selected=k;}}
 nav_buttons=pads[selected];
}
