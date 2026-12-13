// US Disc 1, PCSX-ReARMed libretro. Each invocation owns one boot.
// Test-only equipment writes live in disposable system RAM. No save card I/O.
#include "libretro.h"
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Keep validation enabled in the capture harness.
#endif

namespace {
using State = std::vector<uint8_t>;
std::string prefix;
unsigned button = 50, width, height;
std::vector<uint16_t> pixels;

bool environment(unsigned command, void *data) {
    switch (command) {
    case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
    case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:
        *static_cast<const char **>(data) = "./system";
        return true;
    case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:
        return *static_cast<retro_pixel_format *>(data) == RETRO_PIXEL_FORMAT_RGB565;
    case RETRO_ENVIRONMENT_GET_CAN_DUPE:
        *static_cast<bool *>(data) = true;
        return true;
    case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:
        *static_cast<bool *>(data) = false;
        return true;
    case RETRO_ENVIRONMENT_GET_VARIABLE: {
        auto *v = static_cast<retro_variable *>(data);
        std::string key(v->key);
        if (key == "pcsx_rearmed_bios") v->value = "HLE";
        else if (key == "pcsx_rearmed_drc" || key == "pcsx_rearmed_frameskip" ||
                 key == "pcsx_rearmed_gpu_thread_rendering") v->value = "disabled";
        else return false;
        return true;
    }
    default: return false;
    }
}

void video(const void *frame, unsigned w, unsigned h, size_t pitch) {
    if (!frame) return;
    width = w;
    height = h;
    pixels.resize(w*h);
    for (unsigned row = 0; row < h; ++row)
        std::memcpy(pixels.data()+row*w, static_cast<const char *>(frame)+row*pitch, w*2);
}

void shot(const std::string &tag, unsigned expected = 512) {
    assert(width == expected && height == (prefix=="A1" && expected==512 ? 480u : 240u));
    std::ofstream out("still/"+prefix+tag+".ppm",std::ios::binary);
    out << "P6\n" << width << " " << height << "\n255\n";
    for (auto i : pixels) {
        out.put((i>>11)*255/31);
        out.put(((i>>5)&63)*255/63);
        out.put((i&31)*255/31);
    }
    out.close();
    assert(out);
}

State mark() {
    State buf(retro_serialize_size());
    assert(retro_serialize(buf.data(),buf.size()));
    return buf;
}

void restore(const State &s) {
    assert(retro_unserialize(s.data(),s.size()));
}

// Nonnegative steps are idle frames. Negative steps encode a four-frame tap.
constexpr int X=-1, Start=-4, Down=-6, Right=-8, Circle=-9, Triangle=-10, R1=-12;
void run(std::initializer_list<int> steps) {
    for (int k : steps) {
        button = k < 0 ? -k-1 : 50;
        for (int n = k < 0 ? 4 : k; n; --n) retro_run();
    }
}

void gear(int slot, int value) {
    assert(slot >= 0 && slot < 5 && value > 0 && value <= 254);
    auto *ram = static_cast<uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    assert(ram && retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)==2097152);
    auto *field = ram + 0x6ebc8 + 32 + 2*slot;
    if (slot >= 2) assert(field[0] == 0 && field[1] == 0);
    field[0] = uint8_t(value);
    field[1] = 0;
}

std::string padded(int n, int digits) {
    auto s = std::to_string(n);
    return std::string(digits-s.size(),'0') + s;
}

// Optional R14/R15 route. Keep test gear and states local to each cold boot.
void clip(const char *name) {
    std::ofstream out("movie/"+prefix+name+".raw",std::ios::binary);
    for (int i=0;i<165;i++) {
        run({1});
        assert(width==512 && height==240 && pixels.size()==512*240);
        out.write(reinterpret_cast<const char *>(pixels.data()),pixels.size()*2);
    }
    out.close();
    assert(out);
}

void capture(bool headings) {
    run({1100,Start,230,Start,56,X,100,X,85,X,150});
    if (prefix=="A1") run({X,60,X,270,Down,21,X,60,X,156,Start,112,Start,214});
    else run({X,60,X,80,Start,40,X,90,Down,22,X,40,X,140,Start,90,Start,240});
    run({230,X,70,X,75,X,75,X,100,X,130,X,43,X,44,X,45,X,78,X,42,X,45,X,50,X,41,
         X,59,X,42,X,55,X,41,X,140});
    for (int i=0;i<12;i++) run({X,45});
    run({150});
    auto field=mark();
    run({Triangle,195});
    auto party=mark();
    if (headings) shot("party");
    run({X,45,X,134,X,52});
    shot("serge");
    if (headings) clip("serge");
    restore(party);
    run({X,45,Right,26,X,134,X,52});
    shot("kidstatus");
    if (headings) clip("dagger");
    restore(party);
    run({Down,20,Down,20,X,56,X,125});
    if (headings) shot("equip");
    run({Down,42});
    shot("armor");
    if (headings) clip("armor");
    else run({165});
    run({R1,130});
    shot("kidgear");
    if (headings) clip("kidgear");
    restore(field);
    gear(2,204); gear(3,219); gear(4,225);
    run({Triangle,190});
    auto filled=mark();
    run({X,46,X,134,X,65});
    shot("acc");
    if (headings) clip("acc");
    restore(filled);
    run({Down,22,Down,22,X,62,X,134});
    if (headings) shot("slots");
    run({Down,28,Down,32});
    shot("slot1");
    if (headings) {
        clip("slots");
        run({Down,32});
        shot("slot2");
        run({Down,32});
        shot("slot3");
    }
    if (prefix=="C1") return;
    if (prefix=="D1" || headings) {
        restore(field);
        for (int i=0;i<6;i++) {
            run({Triangle,190,X,42,Right,25,X,130,X,53});
            shot("retgear"+std::to_string(i));
            run({Circle,120,Circle,194});
            shot("retfield"+std::to_string(i),320);
        }
        run({Triangle,185});
        shot("retmenu");
        if (headings) return;
    }
    restore(party);
    run({X,45,X,135,X,51});
    auto pose=mark();
    for (int screen=0;screen<2;screen++) {
        if (screen) {
            restore(party);
            run({Down,22,Down,22,X,68,X,112});
        }
        for (int w=32;w<=122;w++) {
            if (w==86 || w==94 || w==100 || w==109 || w==116) continue;
            if (!screen) restore(pose);
            gear(0,w);
            gear(1,150+(w-32)%28);
            run({screen ? 8 : 7});
            shot((screen ? "er" : "lr")+padded(w,3));
        }
    }
    for (int j=0;j<23;j++) {
        restore(party);
        for (int i=0;i<3;i++) gear(i+2,186+3*j+i);
        auto sample=mark();
        run({X,42,X,130,X,35});
        shot("status"+padded(j,2));
        restore(sample);
        run({Down,22,Down,22,X,60,X,100});
        shot("equipped"+padded(j,2));
    }
}
}

int main(int argc,char **argv) {
    bool headings = argc==4 && std::string(argv[3])=="--headings";
    if ((!headings && argc!=3) || std::string(argv[1]).size()!=1 ||
        !std::strchr(headings ? "DF" : "ABCD",argv[1][0])) {
        std::cerr << "Usage: capture A|B|C|D disc1.cue or capture D|F disc1.cue --headings\n";
        return 2;
    }
    prefix=std::string(argv[1])+"1";
    if (headings) std::filesystem::create_directory("movie");
    std::filesystem::create_directory("still");
    std::filesystem::create_directory("system");
    std::string path=std::filesystem::absolute(argv[2]).string();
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
    capture(headings);
    retro_unload_game();
    retro_deinit();
    return 0;
}
