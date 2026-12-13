// Cold-boot timing with one set of inputs per process. Only counters are output.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>
#include <algorithm>

namespace {
using Mask=std::vector<uint8_t>;
Mask ink(unsigned x,unsigned y,unsigned x2,unsigned y2) {
    Mask a;
    if(width!=640) return a;
    unsigned scale=height/240;
    for(unsigned j=y*scale;j<y2*scale;j++)
        for(unsigned i=x;i<x2;i++) a.push_back(((pixels[j*width+i]>>5)&63)>38);
    return a;
}
int score(const Mask &a,const Mask &b) {
    if(a.size()!=b.size() || b.empty()) return -1;
    int match=0,total=0;
    for(size_t i=0;i<a.size();i++) {
        match+=a[i]&b[i];
        total+=a[i]|b[i];
    }
    return 1000*match/std::max(1,total);
}
int red(int x,int y,int x2,int y2) {
    if(width!=640) return -1;
    int n=0;
    for(int j=y*(height/240);j<y2*(height/240);j++)
        for(int i=x;i<x2;i++) {
            auto c=pixels[j*width+i];
            n+=((c>>11)>15 && ((c>>5)&63)<24 && (c&31)<13);
        }
    return n;
}
void measure(int delay,int early) {
    printf("RAM %zu\n",retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM));
    int down=1334+delay, confirm=down+61;
    std::vector<Mask> title,card;
    std::vector<int> first,second;
    for(int t=0;t<=confirm+425;t++) {
        setenv("CC_CLOCK",std::to_string(t).c_str(),1);
        auto tap=[t](int begin) { return t>=begin && t<begin+4; };
        button=tap(1100)||tap(1334)?3:tap(down)||tap(confirm+early)?5:tap(confirm)?0:50;
        retro_run();
        if(t>=1334 && t<down+6) title.push_back(ink(55,140,244,204));
        if(t>=confirm) {
            card.push_back(ink(175,178,467,217));
            first.push_back(red(196,184,235,193));
            second.push_back(red(196,194,235,203));
        }
    }
    int t0=-1,t1=-1,t2=-1,p1=-1,p2=-1;
    for(int i=0;i<(int)title.size();i++)
        if(score(title[i],title.back())>=650) { t0=i; break; }
    for(int i=0;i<(int)card.size();i++) {
        if(score(card[i],card.back())>=650 && t1<0) t1=i;
        if(first[i]>10 && p1<0) p1=i;
        if(second[i]>10 && p2<0) p2=i;
        if(score(card[i],card.back())>=950 && t2<0) t2=i;
    }
    printf("START 1334 DOWN %d CONFIRM %d NEXT %d TITLE %d SLOTS %d FULL %d P1 %d P2 %d LAST %d %d\n",
           down,confirm,early,t0,t1,t2,p1,p2,first.back(),second.back());
}
}
int main(int argc,char **argv) {
    if (argc!=4) return 2;
    std::filesystem::create_directory("system");
    auto path=std::filesystem::absolute(argv[1]).string();
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll([](){});
    retro_set_input_state([](unsigned p,unsigned d,unsigned,unsigned b)->int16_t {
        return !p && d==RETRO_DEVICE_JOYPAD && button==b;
    });
    retro_set_audio_sample_batch([](const int16_t *,size_t n){return n;});
    retro_set_audio_sample([](int16_t,int16_t){});
    retro_init();
    retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    measure(std::atoi(argv[2]),std::atoi(argv[3]));
    retro_unload_game();
    retro_deinit();
}
