// Private PCSX-ReARMed QA. Additional screens and temporary names.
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

void exercise(bool expanded, const std::string &route) {
    constexpr int Up=-5;
    assert(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==(expanded?8u:2u)*1024*1024);
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
    if(expanded) run({80,Start,40,X,228,Down,22,X,40,X,140,Start,90,Start,240});
    else run({270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250});
    if(route=="--tight") {
        auto *ram=static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
        assert(ram && !ram[0x6ebec] && !ram[0x6ebed]);
        ram[0x6ebec]=251;
        run({Triangle,190,Down,22,Down,22,X,60,X,150,Down,36,Down,80});
        record("gear251");
        return;
    }
    if(route=="--items") {
        // Disposable flag set. Omit the seven unused entries 54 to 60.
        auto *ram=static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
        uint64_t flags=~(uint64_t(127)<<53);
        assert(ram);
        std::memcpy(ram+0x712d8,&flags,8);
        run({Triangle,190,Down,42,Down,42,Down,42,X,195});
        for(int i=1;i<=64;i++) {
            if(i>=54 && i<=60) continue;
            if(i>1) run({Down,38});
            auto key="item"+padded(i,2);
            record(key);
            if(i>1) std::filesystem::remove("trace/"+prefix+"-"+key+".vrm");
        }
        return;
    }
    auto field=mark();
    run({Triangle,190});
    record("main");
    auto party=mark();
    run({X,60,X,170});
    record("profile");
    run({X,75});
    record("equipped");
    restore(party);
    run({Down,24,Down,40,X,62,X,146,Down,42});
    record("armor");
    run({Down,42});
    record("accessories");
    restore(party);
    run({Down,50,X,180,X,185});
    record("use");
    run({X,170});
    record("useitem");
    restore(party);
    run({Down,50,X,180,Down,42,X,55,X,180});
    record("allocate");
    run({Down,42});
    record("remove");
    restore(party);
    run({Down,42,Down,42,Down,42,X,185});
    record("items");
    restore(party);
    run({Up,42,Up,42,X,185});
    record("customize");
    run({Down,30,Down,30,Down,30,Down,30,Right,38,X,158});
    record("fieldpad");
    run({Right,64});
    record("battlepad");
    // Only the editable lead name in the in-memory roster is changed.
    // Six positions per test. In this version the encoded start of A is 0x32.
    const std::string chars="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
    for(const std::string key:{"ABCDEF","GHIJKL","MNOPQR","STUVWX","YZabcd",
                               "efghij","klmnop","qrstuv","wxyzMm","012345","6789ty",
                               "MmMmMm","Mythri","gjpqyt","WWWWWW","tttttt"}) {
        restore(field);
        auto *mem=static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
        assert(mem && !std::memcmp(mem+0x719b0,"DP]RP\0\0",7));
        for(int j=0;j<6;j++) mem[0x719b0+j]=40+chars.find(key[j]);
        run({Triangle,195});
        record("name"+key);
    }
}
}
int main(int argc,char **argv) {
    if ((argc!=3 && argc!=4) || (std::string(argv[1])!="A1" && std::string(argv[1])!="R2" && std::string(argv[1])!="R8")) return 2;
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
    std::filesystem::create_directory("trace");
    std::string route=argc==4 ? argv[3] : "";
    if(!route.empty() && route!="--items" && route!="--tight") return 2;
    exercise(prefix=="R8",route);
    retro_unload_game();
    retro_deinit();
}
