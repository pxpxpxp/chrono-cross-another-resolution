// Disc 1. Direct input from cold boot, no state restore or RAM writes.
// Use the same 512-wide party region and threshold as the prior speed tests.
#include "clock18.inc"
namespace {
Mask party() {
    Mask a;
    if(width!=512 || height!=240) return a;
    for(int y=32;y<158;y++)
        for(int x=254;x<486;x++) a.push_back(((pixels[y*width+x]>>5)&63)>38);
    return a;
}
void game(bool slow_boot) {
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
    if(slow_boot) run({80,Start,40,X,182,46,Down,22,X,40,X,140,Start,90,Start,240});
    else run({178,92,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250});
    assert(width==320 && height==240);
    for(int pass=0;pass<2;pass++) {
        std::vector<Mask> samples;
        for(int i=0;i<190;i++) {
            button=i<4 ? 9 : 50;
            retro_run();
            samples.push_back(party());
        }
        assert(std::count(samples[174].begin(),samples[174].end(),1)>100);
        int at=0;
        while(at<175 && score(samples[at],samples[174])<650) ++at;
        assert(at<175);
        printf("TRIANGLE %d PARTY %d\n",pass+1,at);
        run({X,42,Right,25,X,130,X,53,Circle,120,Circle,194});
        assert(width==320 && height==240);
    }
}
}
int main(int argc,char **argv) {
    if(argc!=3) return 2;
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
    auto ram=retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM);
    printf("RAM %zu\n",ram);
    game(std::string(argv[2])=="R18" && ram==8388608);
    retro_unload_game();
    retro_deinit();
}
