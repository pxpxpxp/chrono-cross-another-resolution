// Private US Disc 1 replay. The temporary P runs never write a ROM, BPS or card.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>

namespace {
bool expanded, trial, stock;
std::string route;
constexpr int W = 512;
constexpr uint32_t site = 0x18a5a8;
const uint32_t orig[] = {0x00402825,0x0220c825,0x0320f809,0x02a02025};
// For these captures only, direct the suspended draw after the list scan
// to R15's installed converter, keeping the existing 0x7a30 byte bound.
// lui s4,8019 / ori s4,s4,4200 / j 8018aa00 / addiu s3,s4,7a30
const uint32_t test[] = {0x3c148019,0x36944200,0x08062a80,0x26937a30};
void clip_menu(std::string tag, int count=128) {
    std::string file="trace/"+prefix+"-"+tag;
    assert(!std::filesystem::exists(file+".rgb"));
    std::ofstream stream(file+".rgb",std::ios::binary);
    auto *ram=static_cast<unsigned char *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    assert(ram && retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==(expanded ? 8388608 : 2097152));
    bool probe=trial && tag!="name" && tag!="allocate";
    setenv("CC_AUDIT",file.c_str(),1);
    for(int i=0;i<count;i++){
        if(probe && i==8){
            assert(!std::memcmp(ram+site,orig,sizeof(orig)));
            std::memcpy(ram+site,test,sizeof(test));
        }
        if(probe && i==18){
            assert(!std::memcmp(ram+site,test,sizeof(test)));
            std::memcpy(ram+site,orig,sizeof(orig));
        }
        setenv("CC_FRAME",std::to_string(i).c_str(),1);
        button=(tag!="name" && i>=8 && i<12) ? 0 : 50;
        retro_run();
        assert(width==W && height==(stock ? 480u:240u));
        stream.write(reinterpret_cast<const char *>(pixels.data()),pixels.size()*2);
    }
    stream.close();
    assert(stream);
    unsetenv("CC_AUDIT");
}

void replay(){
    // Same button schedule as the R15 speed edits, separate boot per run.
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
    if(expanded) run({80,Start,40,X,182}); else run({178});
    if(route=="reel") clip_menu("name",15); else run({15});
    if(expanded) run({31,Down,22,X,40,X,140,Start,90,Start,240});
    else run({77,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({150,100,Triangle,219});
    if(route=="reel"){
        run({X,52});
        clip_menu("status");
        run({72,R1,203,Circle,133,Circle,110,Circle,160,24,Triangle,204,Down,24,Down,40,X,54});
        clip_menu("equip");
    } else if(route=="use"){
        run({Down,34,X,52});
        clip_menu("use");
    } else {
        run({Down,34,X,60,Down,40,X,57});
        clip_menu("allocate");
    }
}
}

int main(int argc,char **argv) {
    if(argc!=4) return 2;
    prefix=argv[1];
    route=argv[3];
    assert(route=="reel" || route=="use" || route=="allocate");
    assert(prefix=="A2" || prefix=="F2" || prefix=="F8" || prefix=="P2" || prefix=="P8");
    trial=prefix[0]=='P';
    stock=prefix[0]=='A';
    expanded=prefix[1]=='8';
    assert(!trial || route!="allocate");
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
    replay();
    retro_unload_game();retro_deinit();
    return 0;
}
