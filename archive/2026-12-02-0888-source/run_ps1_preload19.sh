#!/usr/bin/env bash
# Three arguments: private disc folder, working 2 MiB clock core, working 8 MiB clock core.
# Each core directory should already have prepare_ps1_clock18.py applied and be built.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
disc=$(realpath "$1")
core2=$(realpath "$2")
core8=$(realpath "$3")
mkdir preload19
cd preload19
mkdir bench
unset CC_R18 CC_REJECT CC_CLOCK
sed 's/int main(/int clock_entry(/;s/retro_deinit();/retro_deinit(); return 0;/' \
    "$src/capture_ps1_clock18.cpp" >clock18.inc
for mb in 2 8; do
    core=$core2
    if [[ $mb == 8 ]]; then core=$core8; fi
    for action in preload open; do
        g++ -std=c++17 -O2 -I. -I"$src" -I"$core/deps/libretro-common/include" \
            "$src/capture_ps1_${action}19.cpp" "$core/pcsx_rearmed_libretro.so" -o "$action$mb"
    done
    "./open$mb" "$disc/P1.cue" R18 >"bench/R18-$mb.open"
    "./open$mb" "$disc/L1.cue" R19 >"bench/R19-$mb.open"
done
while IFS=, read -r build d mb delay down invalidate rest; do
    (
        key=L$d
        if [[ $build == R18 ]]; then key=P$d; export CC_R18=1; fi
        name=$key
        if [[ $invalidate == True ]]; then name=${key}fail; export CC_REJECT=1; fi
        stem=bench/$name-$mb-$delay-$down
        "./preload$mb" "$disc/$key.cue" "$delay" "$down" "$disc/$key.bin" "$mb" \
            >"$stem.times" 2>"$stem.reads"
    )
done < <(tail -n +2 "$src/ps1-r19-preload.csv")
python3 "$src/test_ps1_preload19.py" bench result.csv
diff -u "$src/ps1-r19-preload.csv" result.csv
