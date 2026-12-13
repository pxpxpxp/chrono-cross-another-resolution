// Diagnostic only. Reuse the R14 libretro callbacks and button definitions.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>

namespace {
void sample(const std::string &tag, int n=15) {
    auto path = "trace/"+prefix+"-"+tag;
    assert(!std::filesystem::exists(path));
    setenv("CC_AUDIT", path.c_str(), 1);
    for (int i=0;i<n;i++) {
        setenv("CC_FRAME",std::to_string(i).c_str(),1);
        run({1});
    }
    unsetenv("CC_AUDIT");
    assert(width==512 || width==640);
    assert(height==240 || height==480);
    std::ofstream out(path+".raw",std::ios::binary);
    out.write(reinterpret_cast<const char *>(pixels.data()), pixels.size()*2);
    out.close();
    assert(out && std::filesystem::exists(path));
}

void title(bool probe) {
    run({1100,Start,230,Start,262});
    sample("choice",55);
    run({63,66,Down,57});
    if (probe) {
        // In this process only, ask the converter to take its normal
        // unrecognized-character path. Never write to disc or a save file.
        auto *mem=static_cast<unsigned char *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
        assert(mem && retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)>=2097152);
        uint32_t call,branch,pass=0x00001021;
        std::memcpy(&call,mem+0x1f5668,4);
        std::memcpy(&branch,mem+0x1f5694,4);
        assert(call==0x0c07d3c4 && branch==0x10400006);
        std::memcpy(mem+0x1f5668,&pass,4);
    }
    run({X,257}); sample("selector");
    run({X,135}); sample("empty1");
    run({200,Down,53}); sample("second");
    run({X,135}); sample("empty2");
}

void checks() {
    constexpr int Up=-5;
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X,270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for (int i=0;i<12;i++) run({X,45});
    run({150,100,Triangle,190});
    sample("party");
    auto menu=mark();
    run({X,60,X,170}); sample("status"); run({R1,200}); sample("kid");
    restore(menu); run({Down,24,Down,40,X,62,X,146}); sample("gear");
    restore(menu); run({Up,56,X,206,Down,63}); sample("load"); run({X,240}); sample("gamecard");
    restore(menu); run({Down,50,X,180}); sample("elements");
    run({Down,42,X,55,X,180}); sample("allocate");
    restore(menu); run({Down,42,Down,42,Down,42,X,185}); sample("items");
    restore(menu); run({Up,42,Up,42,X,185}); sample("customize");
    run({Down,30,Down,30,Down,30,Down,30,Right,38,X,158}); sample("controller");
}
}

int main(int argc,char **argv) {
    if(argc!=4) return 2;
    prefix=argv[1];
    std::string mode=argv[3];
    assert(mode=="title" || mode=="probe" || mode=="game");
    assert(prefix.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")==std::string::npos);
    assert(mode!="probe" || prefix[0]=='P');
    std::filesystem::create_directory("system");
    std::filesystem::create_directory("trace");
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
    if(mode=="game") checks(); else title(mode=="probe");
    retro_unload_game();retro_deinit();
    return 0;
}
