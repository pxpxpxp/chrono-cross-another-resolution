// Private PCSX-ReARMed QA. Profile, Elements, Customize and Controller settings.
// The original and each candidate use separate cold boots. No save writes.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>

namespace {
void record(const std::string &key) {
    std::string file="trace/"+prefix+"-"+key;
    assert(!std::filesystem::exists(file));
    setenv("CC_AUDIT",file.c_str(),1);
    setenv("CC_FRAME","0",1);
    run({1});
    unsetenv("CC_AUDIT");
    assert(width==512 && height==(prefix=="A1" ? 480u:240u));
    std::ofstream stream(file+".raw",std::ios::binary);
    stream.write(reinterpret_cast<const char *>(pixels.data()),pixels.size()*2);
    stream.close();
    assert(stream && std::filesystem::exists(file));
}

void exercise(bool expanded) {
    constexpr int Up=-5;
    assert(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==(expanded?8u:2u)*1024*1024);
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
    run({270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250});
    run({Triangle,190});
    auto party=mark();
    for(int hero=0;hero<2;hero++) {
        restore(party);
        run({X,60});
        if(hero) run({Right,24});
        run({X,165});
        for(int i=0;i<3;i++) record("prof"+std::to_string(hero)+std::to_string(i));
        run({X,85});
        record("gear"+std::to_string(hero));
    }
    restore(party);
    run({Down,50,X,180,Down,42,X,55,X,180});
    record("slot");
    run({X,105});
    record("action");
    restore(party);
    run({Up,42,Up,42,X,185});
    record("sound");
    auto settings=mark();
    run({Right,40});
    record("mono");
    run({Down,35,Right,35,X,70});
    record("window");
    restore(settings);
    run({Down,30,Down,30,Down,30,Down,30,Right,38,X,158});
    record("pad");
    run({Right,64});
    record("fight");
    run({Down,40,X,60});
    record("change");

}
}
int main(int argc,char **argv) {
    if (argc!=3 || (std::string(argv[1])!="A1" && std::string(argv[1])!="R2" && std::string(argv[1])!="R8")) return 2;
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
    retro_set_controller_port_device(0,RETRO_DEVICE_SUBCLASS(RETRO_DEVICE_ANALOG,1));
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    std::filesystem::create_directory("trace");
    exercise(prefix=="R8");
    retro_unload_game();
    retro_deinit();
}
