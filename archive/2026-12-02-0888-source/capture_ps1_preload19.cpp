// Cold-boot clock with a private BIN comparison. One process per observation.
// Only CC_REJECT runs alter RAM, at the final prefix word, in this process only.
#include "libretro.h"
static void observed_step();
#define retro_run observed_step
#include "clock18.inc"
#undef retro_run

static std::vector<unsigned char> expected;
static bool expanded,previous,reject;
static int full=-1,movie=-1;
static constexpr size_t prefix_size=736*2048;
static void observed_step() {
    static int t=-1;
    ++t;
    retro_run();
    if(t>=810 && t<1100 && movie<0 &&
       std::count_if(pixels.begin(),pixels.end(),[](uint16_t v){return ((v>>5)&63)>=12;})>300)
        movie=t;
    if(!expanded) return;
    auto *ram=static_cast<unsigned char *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    assert(ram && retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==8388608);
    auto *cache=ram+0x480000;
    if(t==1000) {
        bool same=!memcmp(cache,expected.data(),prefix_size);
        assert(previous!=same);
        assert(memcmp(cache+prefix_size,expected.data()+prefix_size,expected.size()-prefix_size));
        if(reject) memset(cache+prefix_size-4,0,4);
    }
    if(t>=1600 && full<0 && !memcmp(cache+expected.size()-4,expected.data()+expected.size()-4,4)) {
        if(!memcmp(cache,expected.data(),expected.size())) full=t;
    }
}
int main(int argc,char **argv) {
    if(argc!=6) return 2; // CUE, Down after Start, Down after X, BIN, MiB
    expanded=std::atoi(argv[5])==8;
    previous=std::getenv("CC_R18")!=nullptr;
    reject=std::getenv("CC_REJECT")!=nullptr;
    assert(!reject || (expanded && !previous));
    std::ifstream bin(argv[4],std::ios::binary);
    expected.resize(923*2048);
    for(int i=0;i<923;++i) {
        bin.seekg((5113+i)*2352+24);
        assert(bin.read(reinterpret_cast<char *>(expected.data()+i*2048),2048));
    }
    int code=clock_entry(4,argv);
    std::printf("MOVIE %d PREFIX %d REJECT %d EXACT %d\n",movie,
                int(expanded&&!previous),int(reject),full);
    std::fflush(stdout);
    assert(!expanded || full>0);
    return code;
}
