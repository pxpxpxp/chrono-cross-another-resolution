// Extra comparators for R18. A1 is stock 2 MiB. K1 is R18 8 MiB.
// The latter uses a continuous, independent boot, without a named state.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main

namespace {
void menus(bool expanded) {
    assert(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==(expanded?8u:2u)*1024*1024);
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
    if (expanded) run({80,Start,40,X,228,Down,22,X,40,X,140,Start,90,Start,240});
    else run({270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    if (expanded) {
        run({250,Triangle,190});
        shot("party8");
        run({Down,24,Down,40,X,62,X,180});
        shot("equip8");
        run({Down,42});
        shot("armor8");
        run({Down,42});
        shot("acc8");
        run({Circle,110,Circle,110,Circle,190});
        shot("field8",320);
        return;
    }
    run({150});
    auto field=mark();
    run({Triangle,195});
    auto party=mark();
    run({X,45,X,134,X,52});
    shot("serge");
    restore(party);
    run({X,45,Right,26,X,134,X,52});
    shot("kidstatus");
    restore(party);
    run({Down,20,Down,20,X,56,X,125});
    shot("equip");
    run({Down,42});
    shot("armor");
    run({165,R1,130});
    shot("kidgear");
    restore(field);
    gear(2,204); gear(3,219); gear(4,225);
    run({Triangle,190});
    auto filled=mark();
    run({X,46,X,134,X,65});
    shot("acc");
    restore(filled);
    run({Down,22,Down,22,X,62,X,134});
    shot("slots");
    run({Down,28,Down,32});
    shot("slot1");
    run({165,Down,32});
    shot("slot2");
    run({Down,32});
    shot("slot3");
}
}

int main(int argc,char **argv) {
    if (argc!=3 || (std::string(argv[1])!="A1" && std::string(argv[1])!="K1")) return 2;
    prefix=argv[1];
    std::filesystem::create_directory("still");
    std::filesystem::create_directory("system");
    auto path=std::filesystem::absolute(argv[2]).string();
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll([](){});
    retro_set_input_state([](unsigned p,unsigned device,unsigned,unsigned b)->int16_t {
        return !p && device==RETRO_DEVICE_JOYPAD && button==b;
    });
    retro_set_audio_sample_batch([](const int16_t *,size_t n){return n;});
    retro_set_audio_sample([](int16_t,int16_t){});
    retro_init();
    retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    menus(prefix=="K1");
    retro_unload_game();
    retro_deinit();
}
