#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <errno.h>
#include <dlfcn.h>
#include <pthread.h>
static struct stat target;static unsigned count,ready;static uint64_t offset[128],size;static unsigned char data[128][2352];static unsigned long calls,hits,denied;
static size_t(*real_fread)(void*,size_t,size_t,FILE*);static size_t(*real_fwrite)(const void*,size_t,size_t,FILE*);static void*(*real_mmap)(void*,size_t,int,int,int,off_t);
static void fail(void){const char*m="CCOVERLAY fatal configuration\n";syscall(SYS_write,2,m,strlen(m));_exit(92);}
static void exact(int fd,void*p,size_t n){while(n){ssize_t r=syscall(SYS_read,fd,p,n);if(r<=0)fail();p=(char*)p+r;n-=r;}}
__attribute__((constructor))static void start(void){const char*base=getenv("CC_OVERLAY_BASE"),*patch=getenv("CC_OVERLAY_PATCH");real_fread=dlsym(RTLD_NEXT,"fread");real_fwrite=dlsym(RTLD_NEXT,"fwrite");real_mmap=dlsym(RTLD_NEXT,"mmap");if(!real_fread||!real_fwrite||!real_mmap)fail();if(!base&&!patch)return;if(!base||!patch||stat(base,&target)||!S_ISREG(target.st_mode))fail();int fd=syscall(SYS_openat,AT_FDCWD,patch,O_RDONLY,0);if(fd<0)fail();char magic[8];exact(fd,magic,8);exact(fd,&size,8);exact(fd,&count,4);if(memcmp(magic,"CCOVL001",8)||size!=(uint64_t)target.st_size||!count||count>128)fail();for(unsigned i=0;i<count;i++){exact(fd,offset+i,8);exact(fd,data[i],2352);if(offset[i]%2352||offset[i]>size-2352||(i&&offset[i]<=offset[i-1]))fail();}char byte;if(syscall(SYS_read,fd,&byte,1)!=0)fail();syscall(SYS_close,fd);ready=1;}
static int matches(int fd){struct stat st;return ready&&fd>=0&&!fstat(fd,&st)&&st.st_dev==target.st_dev&&st.st_ino==target.st_ino;}
static void merge(void*buf,uint64_t pos,size_t n){__sync_fetch_and_add(&calls,1);if(pos>size||n>size-pos)fail();for(unsigned i=0;i<count;i++){uint64_t a=offset[i],b=a+2352,end=pos+n;if(end<=a||pos>=b)continue;uint64_t lo=pos>a?pos:a,hi=end<b?end:b;memcpy((char*)buf+(lo-pos),data[i]+(lo-a),hi-lo);__sync_fetch_and_add(&hits,1);}}
ssize_t read(int fd,void*buf,size_t n){int match=matches(fd);off_t pos=match?syscall(SYS_lseek,fd,0,SEEK_CUR):0;ssize_t r=syscall(SYS_read,fd,buf,n);if(match&&r>0){if(pos<0)fail();merge(buf,pos,r);}return r;}
ssize_t pread(int fd,void*buf,size_t n,off_t pos){ssize_t r=syscall(SYS_pread64,fd,buf,n,pos);if(matches(fd)&&r>0){if(pos<0)fail();merge(buf,pos,r);}return r;}
ssize_t pread64(int fd,void*buf,size_t n,off64_t pos){return pread(fd,buf,n,pos);}
size_t fread(void*buf,size_t elem,size_t n,FILE*f){if(!real_fread){real_fread=dlsym(RTLD_NEXT,"fread");if(!real_fread)fail();}if(!matches(fileno(f)))return real_fread(buf,elem,n,f);flockfile(f);off_t pos=ftello(f);size_t r=real_fread(buf,elem,n,f);off_t end=ftello(f);if(pos<0||end<pos||(uint64_t)(end-pos)>SIZE_MAX)fail();if(end>pos)merge(buf,pos,end-pos);funlockfile(f);return r;}
#undef fread_unlocked
size_t fread_unlocked(void*buf,size_t elem,size_t n,FILE*f){return fread(buf,elem,n,f);}
ssize_t write(int fd,const void*buf,size_t n){if(matches(fd)){denied++;errno=EROFS;return-1;}return syscall(SYS_write,fd,buf,n);}
ssize_t pwrite(int fd,const void*buf,size_t n,off_t pos){if(matches(fd)){denied++;errno=EROFS;return-1;}return syscall(SYS_pwrite64,fd,buf,n,pos);}
ssize_t pwrite64(int fd,const void*buf,size_t n,off64_t pos){return pwrite(fd,buf,n,pos);}
size_t fwrite(const void*buf,size_t elem,size_t n,FILE*f){if(matches(fileno(f))){denied++;errno=EROFS;return 0;}if(!real_fwrite){real_fwrite=dlsym(RTLD_NEXT,"fwrite");if(!real_fwrite)fail();}return real_fwrite(buf,elem,n,f);}
void*mmap(void*a,size_t n,int prot,int flags,int fd,off_t off){if(matches(fd)){denied++;errno=ENOTSUP;return MAP_FAILED;}if(!real_mmap){real_mmap=dlsym(RTLD_NEXT,"mmap");if(!real_mmap)fail();}return real_mmap(a,n,prot,flags,fd,off);}
__attribute__((destructor))static void finish(void){if(ready){char b[160];int n=snprintf(b,sizeof b,"CCOVERLAY reads=%lu sector_hits=%lu denied=%lu read_virtualization_only=1\n",calls,hits,denied);syscall(SYS_write,2,b,n);}}
