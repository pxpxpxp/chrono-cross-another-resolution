// Private US comparison. Each process starts from its own Disc 1 cold boot.
// Controller input only, except for two Key Item clips using temporary flags.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
namespace {
constexpr int Up=-5;

void record_menu(const char *label, int press=0, unsigned w=512) {
    std::ofstream file(prefix+"-"+label+".rgb",std::ios::binary);
    for(int j=0;j<120;++j){
        button=(press && (j==60 || j==61)) ? -press-1 : 50;
        retro_run(); retro_run();
        assert(width==w && height==(prefix=="A1"?480u:240u));
        file.write(reinterpret_cast<const char *>(pixels.data()),pixels.size()*2);
    }
    file.close();
    assert(file);
    std::cout<<label<<std::endl;
}

void title() {
    run({1100,Start,230,Start,262,55,63,66,Down,57,X,257});
    record_menu("slot",Down,640);
}

void menus() {
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X,270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250});
    auto field=mark();
    run({Triangle,190});
    auto menu=mark();
    record_menu("main",Down);
    restore(menu);
    run({X,60,X,170});
    record_menu("serge");
    run({X,90});
    record_menu("armor");
    restore(menu);
    run({X,60,Right,24,X,165});
    record_menu("kid");
    restore(menu);
    run({Down,24,Down,40,X,62,X,146});
    record_menu("equip",Down);
    restore(menu);
    run({Down,50,X,180});
    record_menu("elements",Down);
    run({X,55,X,180});
    auto grid=mark();
    record_menu("allocate",Down);
    restore(grid);
    run({X,105});
    record_menu("action",Down);
    restore(menu);
    run({Up,42,Up,42,X,185});
    auto settings=mark();
    record_menu("custom",Right);
    restore(settings);
    run({Down,35,Right,35,X,70});
    record_menu("window");
    restore(settings);
    run({Down,30,Down,30,Down,30,Down,30,Right,38,X,158});
    record_menu("pad",Down);
    run({Right,64});
    record_menu("fight",Down);
    restore(menu);
    run({Up,56,X,206,Down,63,X,240});
    record_menu("memory",Down,640);
    restore(field);
    auto *ram=static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    uint64_t flags=~(uint64_t(127)<<53);
    assert(ram);
    std::memcpy(ram+0x712d8,&flags,8);
    run({Triangle,190,Down,42,Down,42,Down,42,X,195});
    for(int j=2;j<=51;j++){
        run({Down,38});
        if(j==6) record_menu("ein");
        if(j==51) record_menu("book");
    }
}
}
int main(int argc,char **argv) {
    if(argc!=4) return 2;
    prefix=argv[1];
    std::string mode=argv[3];
    assert(mode=="title" || mode=="game");
    assert(prefix.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")==std::string::npos);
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
    if(mode=="game") menus(); else title();
    retro_unload_game();retro_deinit();
    return 0;
}
