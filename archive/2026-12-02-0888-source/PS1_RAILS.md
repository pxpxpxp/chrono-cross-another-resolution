# R14 · Original gear baselines

[Measurements for each item](ps1-r14-rails.csv) · [Results and hashes](ps1-r14-checks.txt) · [R13 fallback](PS1_BARS.md)

Brett's Mythril Mail reference is the fourth view of the private R13 comparison. In Status the original, R12 and R14 all bring the tail down to the underline. R13 moved it two 240p rows higher. This was a placement error for the requested PS1 appearance. Both the main panel and enlarged detail at 9.9 seconds match their labels. Each column's mean absolute RGB error is lowest against its own fresh capture. The full 3 × 3 scores are in the results.

| Last bright pixel of y in Mythril Mail | US 480i | R12 | R13 | R14 | 240p line |
|---|---:|---:|---:|---:|---:|
| Status | 282 | 140 | 138 | 140 | 140 |
| Equipment | 298 | 146 | 146 | 148 | 148 |

At 480i the rule is two scanlines thick and one bright row continues below it. At 240p the last bright row coincides with the rule. R14 restores the R12 Status placement. Equipment had a lift even in R12, so that menu follows its original PS1 origin instead. The stock baseline takes priority over clearance. R13 retains the raised variant.

## Scope

The [builder](ps1_rails.py) keeps the R13 renderer, green grid fix, R4 native graphics, R5 t spacing and R12 badge. Three immediate bytes in the unpacked R13 overlay return from 12 to 16 at 801dcea8, 801dcebc and 801e666c. This moves the five names in both menus down two output rows without changing their X coordinates, rails, heading positions or glyphs. Both stored and staged overlay copies are checked. No special handling of Mythril, particular letters or chosen items.

- Live US Disc 1, PCSX-ReARMed 739260736b4d6ab22921ffd2391762476199c434, PEOPS, interpreter, HLE, 2 MiB. Separate boots for original, R12, R13 and R14. The matched 512 × 480 and 512 × 240 frames are shown at 4:3. The comparison uses corresponding crops of those frames. Animation phase and time can vary between builds.
- Serge and Kid's weapon and armor views use New Game gear. The full sweep substitutes item IDs in disposable RAM. It tests rendering independently of inventory access and character eligibility. 86 weapon IDs, 28 armor IDs and 69 accessory IDs, twice each across Status and Equipment. IDs 63 and 64 share a label. Each accessory is tested in one of the three slots. No saving or disc modification by the capture program.
- 73 IDs per menu have visible descenders that meet the line. The other 110 end two rows above it. In every case the R14 text mask matches R12 in Status and R12 shifted down two rows in Equipment. R14 and R12 Status gear panels also compare exactly in the paired test poses. The sweep checks existing names. The 73 IDs include 39 with g, 1 with j, 22 with p and 21 with y. These counts overlap. No tested name contains a lowercase q.
- [Numeric table](ps1-r14-rails.csv) uses native, zero-based, inclusive ink bounds with every RGB channel above 145. The rule is measured independently. Multiply rule240 by two for the first 480i rule scanline. Slot numbers 1–5 mean weapon, armor and accessories 1–3. The fixed Status pose avoids counting the moving character model as part of the text. This comparison does not establish pixel identity with 480i or check every animation phase.
- Six consecutive field → Kid's Status gear → field returns followed by a menu reopen passed. Disc 2 booted to Continue and the card selector. No Disc 2 gameplay, swap, 8 MiB, hardware or load-time result. No release changes.

## Reproduction

Run the source scripts with the private extracted R12 and R13 pairs, clean US single-track BINs and fresh output paths. Python 3.10+ and NumPy. The builder reads the R12 BPS as input. Both R14 BPS files apply directly to clean discs.

```sh
python3 ps1_rails.py R12 us1.bin us2.bin R14
python3 test_ps1_rails.py R12 R13 R14 us1.bin us2.bin
python3 package_ps1_rails.py R14 Chrono_Cross_PS1_Layout_240p_R14_Both_Discs.zip
```

For the [capture test](capture_ps1_rails.cpp), set SRC to this source directory and CORE to the pinned PCSX-ReARMed source directory. Use Linux x86-64 and a private empty working directory. Set STOCK, B12, B13 and B14 to the four matching Disc 1 CUEs. The harness writes local PPMs only. It records the branch-specific starting pose in memory. Changes to controller timing or core defaults can invalidate the route.

```sh
make -C "$CORE" -f Makefile.libretro BUILTIN_GPU=peops USE_ASYNC_GPU=0
g++ -O3 -std=c++17 "$SRC/capture_ps1_rails.cpp" -I"$CORE/deps/libretro-common/include" -L"$CORE" -l:pcsx_rearmed_libretro.so -Wl,-rpath,"$CORE" -o capture
./capture A "$STOCK"
./capture B "$B12"
./capture C "$B13"
./capture D "$B14"
python3 "$SRC/test_ps1_live_rails.py" still results.csv
cmp results.csv "$SRC/ps1-r14-rails.csv"
```

For the previous video's label check, decode with FFmpeg and supply the resulting raw frame as the third argument to the [frame test](test_ps1_live_rails.py).

```sh
ffmpeg -v error -ss 9.9 -i Chrono_Cross_R13_Live.mp4 -frames:v 1 -pix_fmt rgb24 -f rawvideo ref.raw
python3 "$SRC/test_ps1_live_rails.py" still results.csv ref.raw
```

The second run with the capture harness reproduced all 691 saved PPMs byte for byte. An optional fourth argument to the frame test reads the original private comparison recording directory. Each file uses the same build letter, 1, the clip key from check_motion and .raw, with 165 uncompressed RGB565 frames. The bright strokes stayed fixed across 40 checks of the six clips on all four builds. Background shading changes during the character animation.
