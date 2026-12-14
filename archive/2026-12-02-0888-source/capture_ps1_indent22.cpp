// Disc 1 PCSX-ReARMed HLE. No save states, no card writes.
// Keep one targeted Key Item in disposable RAM before each menu visit.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <algorithm>

int main(int argc,char **argv) {
    if (argc!=3) return 2;
    prefix=argv[1];
    assert(prefix=="R2" || prefix=="R8");
    std::filesystem::create_directory("still");
    std::filesystem::create_directory("system");
    std::string cue=std::filesystem::absolute(argv[2]).string();
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll([](){});
    retro_set_input_state([](unsigned p,unsigned d,unsigned,unsigned b)->int16_t{
        return !p && d==RETRO_DEVICE_JOYPAD && b==button;
    });
    retro_set_audio_sample_batch([](const int16_t *,size_t n){return n;});
    retro_set_audio_sample([](int16_t,int16_t){});
    retro_init();
    retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
    retro_game_info info={cue.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    assert(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==(prefix=="R8"?8u:2u)*1024*1024);
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X,270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250});
    auto *ram=static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    assert(ram);
    for (int j=0;j<4;j++) {
        uint64_t flags=uint64_t(1)<<(j%2?50:5);
        std::memcpy(ram+0x712d8,&flags,8);
        run({Triangle,190,Down,42,Down,42,Down,42,X,195});
        const auto key=std::to_string(j);
        shot("item"+key);
        run({Circle,120});
        shot("menu"+key);
        run({Circle,210});
        shot("field"+key,320);
        assert(std::count_if(pixels.begin(),pixels.end(),[](uint16_t p){return p!=0;})>20000);
        std::cout << "returned " << j << std::endl;
    }
    run({Triangle,190});
    shot("reopen");
    retro_unload_game();
    retro_deinit();
}
