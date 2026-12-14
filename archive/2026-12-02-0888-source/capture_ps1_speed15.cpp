// PCSX-ReARMed libretro, US Disc 1. Cold boot, controller only, no save states.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <zstd.h>

namespace {
std::ofstream data, indexfile, sound;
unsigned step=0, previousWidth=0;
std::vector<uint16_t> previous;
std::vector<uint8_t> encoded(ZSTD_compressBound(1024*576*2));
size_t samples=0;
bool rolling=false;
size_t audio(const int16_t *p,size_t count) {
    if (rolling) {
        sound.write(reinterpret_cast<const char*>(p),count*4);
        samples+=count;
    }
    return count;
}
void record(std::initializer_list<int> script) {
    rolling=true;
    for (int k:script) {
        button=k<0 ? -k-1 : 50;
        for (int n=k<0?4:k;n;n--) {
            retro_run();
            bool repeat=previousWidth==width && previous==pixels;
            size_t size=repeat?0:ZSTD_compress(encoded.data(),encoded.size(),pixels.data(),pixels.size()*2,1);
            assert(!ZSTD_isError(size) && width*height==pixels.size() && !pixels.empty());
            indexfile<<step++<<" "<<button<<" "<<width<<" "<<height<<" "<<
                data.tellp()<<" "<<size<<" "<<samples<<"\n";
            if (!repeat) {
                data.write(reinterpret_cast<const char*>(encoded.data()),size);
                previous=pixels;
                previousWidth=width;
            }
        }
    }
    rolling=false;
}
}
int main(int argc,char**argv) {
    if (argc<3 || argc>4) return 2;
    const std::string mode=argc==4 ? argv[3] : "race";
    if (mode!="race" && mode!="title" && mode!="name" && mode!="logo" && mode!="menu") return 2;
    prefix=argv[1];
    assert(prefix=="A2" || prefix=="A8" || prefix=="C2" || prefix=="C8");
    std::filesystem::create_directory("system");
    std::string path=std::filesystem::absolute(argv[2]).string();
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll([](){});
    retro_set_input_state([](unsigned p,unsigned d,unsigned,unsigned b)->int16_t{
        return !p && d==RETRO_DEVICE_JOYPAD && b==button;
    });
    retro_set_audio_sample_batch(audio);
    retro_set_audio_sample([](int16_t l,int16_t r){int16_t a[]={l,r};audio(a,1);});
    retro_init();
    retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    const auto bytes=retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM);
    retro_system_av_info av{};
    retro_get_system_av_info(&av);
    std::cout<<prefix<<" RAM "<<bytes<<" rate "<<av.timing.fps<<" Hz audio "<<av.timing.sample_rate<<std::endl;
    assert(bytes==(prefix[1]=='8'?8388608u:2097152u));
    assert(av.timing.fps==60 && av.timing.sample_rate==44100);
    // One independent route per cold boot. Menu captures only the audio bed.
    const std::string key=prefix+mode;
    sound.open(key+".pcm",std::ios::binary);
    assert(sound);
    if (mode!="menu") {
        data.open(key+".z",std::ios::binary);
        indexfile.open(key+".tsv");
        assert(data && indexfile);
    }
    if (mode=="logo") {
        run({1100,Start,72});
        record({540});
    } else if (mode=="title") {
        // File step 0 is core step 1310. Start 1334, Down 1784, X 1845.
        run({1100,Start,206});
        record({24,Start,446,Down,57,X,208,Down,68});
    } else {
        run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X});
        if (mode=="name") {
            record({260,Down,45,Right,46,Right,58});
        } else {
            run({270,Down,21,X,60,X,156,Start,112,Start,214});
            run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
                 X,59,X,42,X,55,X,41,X,140});
            for (int i=0;i<12;i++) run({X,45});
            run({150});
            if (mode=="menu") {
                run({100,Triangle,210});
                rolling=true;
                run({7200});
                rolling=false;
            } else {
                record({100,Triangle,219,X,60,X,188,R1,203,Circle,133,Circle,110,Circle,160,24,
                        Triangle,204,Down,24,Down,40,X,62,X,159,Down,25,Down,42,R1,147,
                        Circle,128,Circle,95,Circle,180,Triangle,185});
            }
        }
    }
    sound.close();
    assert(sound);
    if (mode=="menu") {
        assert(samples>44100*119);
        std::cout<<samples<<" menu samples"<<std::endl;
    } else {
        data.close();
        indexfile.close();
        assert(data && indexfile);
        std::cout<<prefix<<" recorded "<<step<<" steps, "<<samples<<" samples"<<std::endl;
    }
    retro_unload_game();
    retro_deinit();
}
