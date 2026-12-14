// New game through six sequential main-wheel selections. Controller input only.
// Reuse the project HLE libretro callbacks. No memory edits, saves or restores.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>

static void wheel() {
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X,270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for (int i=0;i<12;i++) run({X,45});
    run({150,100,Triangle,190});
    for (int i=41;i<=46;i++) {
        if (i>41) run({Down,54});
        const auto path=prefix+"-"+std::to_string(i);
        assert(!std::filesystem::exists(path));
        run({14});
        setenv("CC_AUDIT",path.c_str(),1);
        setenv("CC_FRAME","0",1);
        run({1});
        unsetenv("CC_AUDIT");
        std::filesystem::remove(path+".vrm");
        assert(width==512 && (height==240 || height==480));
        std::ofstream out(path+".raw",std::ios::binary);
        out.write(reinterpret_cast<const char *>(pixels.data()), pixels.size()*2);
        out.close();
        assert(out && std::filesystem::exists(path));
        std::cout<<path<<" "<<width<<"x"<<height<<std::endl;
    }
}
int main(int argc,char **argv) {
    if (argc!=3) return 2;
    prefix=argv[1];
    assert(prefix=="G2"||prefix=="G8");
    std::filesystem::create_directory("system");
    std::string path=std::filesystem::absolute(argv[2]).string();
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
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    wheel();
    retro_unload_game();
    retro_deinit();
}
