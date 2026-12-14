# Another Resolution 1.5 · Menu timing

[Recorder](capture_ps1_speed15.cpp) · [Checks](test_ps1_speed15.py) · [Measurements](ps1-speed15.csv)

US Disc 1 at Fort Dragonia. Each of four series started from a cold boot and followed the same controller script. A2 and A8 used the original game, C2 and C8 used the [R24](PS1_FIGURES_R24.md) payload. PCSX-ReARMed reported 2,097,152 or 8,388,608 bytes of system RAM and 60 Hz. No game RAM edits, save states or skipped steps. A second cold boot of each series reproduced the RGB565 recordings, step logs and audio byte for byte. The stock gameplay frames were identical across both RAM sizes.

Count elapsed core steps from the first pressed sample to the first exact match of the destination's bright text mask at native resolution. The checker requires a continuous match through the reference step in the CSV. It looks at Serge's party card for Main, the first Profile line for Status and switching characters, and the item description for Equipment. For Main the first match also equals the first nonblack menu frame. For the field it requires a 320 × 240 frame at least 95% as bright as the reference. Brightness uses the mean green channel. These measure image arrival. They exclude controller response, display resynchronization and physical drive timing.

| Transition | Stock, both | 1.5 at 2 MB | 1.5 at 8 MB |
|---|---:|---:|---:|
| First Main | 97 | 95 | 11 |
| Main to Status | 93 | 46 | 66 |
| Switch to Kid | 125 | 70 | 72 |
| Status to Main | 43 | 39 | 41 |
| Main to field, both trips | 21 | 21 | 21 |
| First reopen | 78 | 93 | 12 |
| Open Equipment | 33 | 14 | 17 |
| Equipment to Main | 33 | 34 | 34 |
| Second reopen | 77 | 91 | 12 |

The two 2 MB reopens took 15 and 14 more steps than stock. Equipment to Main took one extra step at both sizes. The 8 MB configuration uses the project's experimental emulator mapping. No hardware speed claim follows from these measurements.

## Reproduce privately

Follow the [core recipe](PS1_FONT_TRACE.md) for the interpreter, PEOPS and expanded RAM setup. The timing builds use plain cores without audit hooks. Apply only the experimental 8 MiB mapping section of [the setup script](prepare_font_trace.py) to the second core. Use the shared libraries built in CORE2 and CORE8. Install libzstd development headers, NumPy and Python zstandard. SRC, CORE2, CORE8 and both CUE paths should be absolute. Use an empty private output directory.

```sh
for n in 2 8; do
  core="$CORE2"
  if [ "$n" = 8 ]; then core="$CORE8"; fi
  g++ -O2 -std=c++17 -I"$SRC" -I"$core/deps/libretro-common/include" \
    "$SRC/capture_ps1_speed15.cpp" "$core/pcsx_rearmed_libretro.so" -lzstd -o "speed$n"
  "./speed$n" "A$n" "$ORIGINAL" >"A$n.log" 2>&1
  "./speed$n" "C$n" "$PATCHED" >"C$n.log" 2>&1
done
python3 "$SRC/test_ps1_speed15.py" . measured.csv
cmp measured.csv "$SRC/ps1-speed15.csv"
```

Each TSV row records the step, controller button (50 when idle), width, height, offset, compressed length and cumulative stereo sample count. A zero length repeats the preceding frame. Retain raw recordings privately.
