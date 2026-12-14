// Run in a new private directory per boot. Only the disposable lead name changes.
// Each sample includes native GPU commands and corresponding displayed RGB565.
#define main unused_rails_main
#include "capture_ps1_rails.cpp"
#undef main
#include <cstdlib>
#include <sstream>

namespace {
const std::string alphabet="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";

std::vector<std::string> fixtures() {
    // Euler circuit over the complete directed graph, including self loops.
    std::vector<size_t> next(alphabet.size()),stack{0};
    std::string circuit;
    while (!stack.empty()) {
        size_t v=stack.back();
        if (next[v]<alphabet.size()) stack.push_back(next[v]++);
        else {circuit+=alphabet[v];stack.pop_back();}
    }
    assert(circuit.size()==1+alphabet.size()*alphabet.size());
    circuit+=circuit.substr(1,5);
    std::vector<std::string> words;
    for(size_t i=0;i<alphabet.size()*alphabet.size();i+=5)
        words.push_back(circuit.substr(i,6));
    for(auto word:{"MmMmMm","MMMMMM","mmmmmm","Mythri","tttttt","gjpqyt","aaaaaa","ssssss","WWWWWW"})
        words.push_back(word);
    return words;
}

void measure(int mb,bool stock) {
    assert(retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==unsigned(mb)*1024*1024);
    run({1100,Start,230,Start,56,X,100,X,85,X,150,X,60,X,270,Down,21,X,60,X,156,Start,112,Start,214});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for(int i=0;i<12;i++) run({X,45});
    run({250,Triangle,190});
    auto ram=static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    assert(ram && !memcmp(ram+0x719b0,"DP]RP\0\0",7));
    int scale=stock?2:1;
    std::ofstream raw("names.rgb",std::ios::binary),names("names.txt");
    auto samples=fixtures();
    for(size_t i=0;i<samples.size();i++) {
        const auto &word=samples[i];
        for(int k=0;k<6;k++) ram[0x719b0+k]=40+alphabet.find(word[k]);
        names<<word<<"\n";
        run({4});
        setenv("CC_FRAME",std::to_string(i).c_str(),1);
        setenv("CC_AUDIT","commands.tmp",1);
        run({1});
        unsetenv("CC_AUDIT");
        assert(width==512 && height==unsigned(240*scale));
        for(int y=30*scale;y<50*scale;y++)
            raw.write(reinterpret_cast<const char *>(pixels.data()+y*width+250),144*2);
    }
    std::fflush(nullptr);
    std::ifstream all("commands.tmp");
    std::ofstream keep("names.gpu");
    unsigned count=0;
    std::string line;
    while(std::getline(all,line)) {
        std::istringstream fields(line);
        unsigned frame,mode,w,xy,uv;
        assert(fields>>frame>>std::hex>>mode>>w);
        assert(w!=0x60ffffff);
        if((w>>24)!=0x64 && (w>>24)!=0x2c) continue;
        assert(fields>>xy>>uv);
        if((uv>>16)==0x2c20 && (xy>>16)<unsigned(36*scale)) {
            keep<<line<<"\n";
            ++count;
        }
    }
    assert(all.eof() && keep && names && raw && count==samples.size()*6*(stock?1:2));
    std::filesystem::remove("commands.tmp");
    std::cout<<mb<<" MiB "<<height<<" lines "<<samples.size()<<" names "<<count<<" draws\n";
}
}
int main(int argc,char **argv) {
    if(argc!=3) return 2;
    prefix=argv[1];
    assert(prefix=="A1" || prefix=="R2" || prefix=="R8");
    assert(!std::filesystem::exists("names.rgb"));
    std::filesystem::create_directory("system");
    auto path=std::filesystem::absolute(argv[2]).string();
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll([](){});
    retro_set_input_state([](unsigned p,unsigned d,unsigned,unsigned b)->int16_t {
        return !p && d==RETRO_DEVICE_JOYPAD && button==b;
    });
    retro_set_audio_sample_batch([](const int16_t *,size_t n){return n;});
    retro_set_audio_sample([](int16_t,int16_t){});
    retro_init();
    retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
    retro_game_info info={path.c_str(),nullptr,0,nullptr};
    assert(retro_load_game(&info));
    measure(prefix=="R8"?8:2,prefix=="A1");
    retro_unload_game();
    retro_deinit();
}
