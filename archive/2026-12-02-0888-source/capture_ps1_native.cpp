// R16. No instruction patches or direct game RAM writes. The B2 menu
// branches use an in-process snapshot. H2/H8 return runs are continuous.
// Use the GPU trace built for capture_ps1_font.cpp. A FIFO lets the
// command checks cover every draw without retaining multi-GB logs.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>
#include <sys/stat.h>
#include <unistd.h>
#include <sys/wait.h>

namespace {
void stage(const char *name) {
    setenv("CC_FRAME",name,1);
}

void exercise(bool expanded) {
    stage("boot");
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
    stage("name");
    if(expanded) run({80,Start,40,X,182}); else run({178});
    shot("name");
    if(expanded) run({46,Down,22,X,40,X,140,Start,90,Start,240});
    else run({92,Down,21,X,60,X,156,Start,112,Start,214});
    stage("intro");
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250});
    shot("field",320);
    if(prefix=="B2") {
        constexpr int Up=-5;
        stage("party");
        run({Triangle,190});
        auto menu=mark();
        stage("status");
        run({X,60,X,170,R1,200});
        shot("kid");
        restore(menu); stage("gear");
        run({Down,24,Down,40,X,62,X,146});
        shot("gear");
        restore(menu); stage("load");
        run({Up,56,X,206,Down,63,X,240});
        shot("gamecard",640);
        restore(menu); stage("elements");
        run({Down,50,X,180,Down,42,X,55,X,180});
        shot("allocate");
        restore(menu); stage("items");
        run({Down,42,Down,42,Down,42,X,185});
        shot("items");
        restore(menu); stage("customize");
        run({Up,42,Up,42,X,185});
        shot("customize");
        stage("controller");
        run({Down,30,Down,30,Down,30,Down,30,Right,38,X,158});
        shot("controller");
        return;
    }
    for(int i=0;i<6;i++) {
        stage("party");
        run({Triangle,190});
        shot("party"+std::to_string(i));
        stage("status");
        run({X,42,Right,25,X,130,X,53});
        shot("gear"+std::to_string(i));
        stage("return");
        run({Circle,120,Circle,194});
        shot("field"+std::to_string(i),320);
    }
    stage("reopen");
    run({Triangle,185});
    shot("reopen");
}
}

int main(int argc,char **argv) {
    if(argc!=3) return 2;
    prefix=argv[1];
    assert(prefix=="H2" || prefix=="H8" || prefix=="B2");
    std::filesystem::create_directory("still");
    std::filesystem::create_directory("system");
    auto fifo=prefix+".fifo";
    assert(mkfifo(fifo.c_str(),0600)==0);
    pid_t child=fork();
    assert(child>=0);
    if(!child) {
        std::ifstream in(fifo);
        std::ofstream out(prefix+".counts");
        std::string row,stage;
        unsigned long draws=0, hits=0;
        auto save=[&](){ if(draws) out<<stage<<" "<<draws<<" "<<hits<<"\n"; };
        while(std::getline(in,row)) {
            auto k=row.find(' ');
            assert(k!=std::string::npos);
            if(row.compare(0,k,stage)!=0) {
                save(); stage=row.substr(0,k); draws=hits=0;
            }
            ++draws;
            if(row.compare(k+5,8,"60ffffff")==0) ++hits;
        }
        save();
        return !out || !draws;
    }
    setenv("CC_AUDIT",fifo.c_str(),1);
    std::string path=std::filesystem::absolute(argv[2]).string();
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll([](){});
    retro_set_input_state([](unsigned p,unsigned d,unsigned,unsigned b)->int16_t{
        return !p && d==RETRO_DEVICE_JOYPAD && b==button;
    });
    retro_set_audio_sample_batch([](const int16_t *,size_t n){return n;});
    retro_set_audio_sample([](int16_t,int16_t){});
    stage("boot");
    retro_init();
    retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    assert(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==(prefix=="H8"?8388608:2097152));
    exercise(prefix=="H8");
    retro_unload_game();retro_deinit();
    std::fflush(nullptr);
    // The trace writer has a static FILE*. Close only its FIFO.
    struct stat expected{},actual{};
    assert(stat(fifo.c_str(),&expected)==0);
    for(int fd=3;fd<1024;fd++)
        if(fstat(fd,&actual)==0 && expected.st_dev==actual.st_dev &&
           expected.st_ino==actual.st_ino) close(fd);
    int status;
    assert(waitpid(child,&status,0)==child && status==0);
    unlink(fifo.c_str());
    return 0;
}
