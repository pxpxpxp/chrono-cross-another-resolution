# 1.5 Heading Test · R25

Private two-disc candidate from [version 1.5](PS1_V15.md). The original 1.5 package remains the fallback. No release files changed.

The 1.5 Elements heading had five output rows. Its baseline and underline shared the last row, and the “nts” suffix started one row below the rest. The [new fit](ps1_heading25.py) uses seven rows for capitals, five for x-height, one for descender clearance and one for the rule. These nine rows run from 19 to 27 inclusive in the 512 × 240 capture, including the ten top border rows. This deliberately grows the caps upward by three rows. The rule now occupies the progressive row containing original scanline 54. Allocate has three blank columns on each side of the slash and four between Use and Elements.

## Scope

One set of letter hints and one [sampling path](ps1_heading25.s) cover seven underlined WIND captions. Each keeps its US width, palette and local X. The right edge of each of the six main selections is X 490 exclusive. The other headings inside Equipment, Allocate, Items, Controller, Customize and the card selector use separate graphics. They remain unchanged. The lower Allocate command on the Elements screen is also a separate style.

| Heading | X range, inclusive | Evidence |
|---|---|---|
| Member’s Condition | 381–489 | Main and Status |
| Allocate / Use Elements | 357–489 | Main and Elements |
| Change Equipment | 387–489 | Main |
| Key Items | 437–489 | Main |
| Configuration | 411–489 | Main |
| MEMORY CARD Operations | 343–489 | Main |
| Current Party Member | Unknown in game | Descriptor and host renderer only |

The joined Elements title uses both sprite and quad inputs. Configuration needs two previously unused rows above its final n. The converter reads each of the ten pieces at one output line per texture row. It checks the WIND palette, texture page, converted command, height and an allowlist of UV origins. The normal path handles other draws. The first trial read a register too soon after an R3000 load, compressing just the quad pieces. The final code puts an independent instruction between the load and its use. The helper fits after the suspended-mode exit at 0x8018a6e8 and before the existing 0x8018a7a8 entry.

## Verification

- [Build](ps1-r25-build.txt), [host tests](ps1-r25-host.txt) and [package](ps1-r25-package.txt). Both clean US BINs, pinned 1.5 BPS inputs, direct and cached resources, compressed copies, checksums, full output hashes and byte-identical repeat builds passed. Host tests covered 540 heading cases and 378 other WIND cases. All 111 letter and sign placements retain a clear column at the next boundary.
- [Wheel captures](ps1-r25-wheel.csv). Disc 1, PCSX-ReARMed interpreter, HLE and PEOPS, 2 MiB and experimental 8 MiB. Controller inputs cycled the six selections in separate runs of stock, 1.5 and R25. All six rules match the original RGB565 samples along their entire length. Neither RAM mode changed a pixel outside the appropriate heading versus 1.5 in those views.
- [Menu checks](ps1-r25-live.csv) and [continuous playback](ps1-r25-runtime.txt). Twenty-two menu stills, 100 title samples, 107,330 other draw samples and 5,128 continuous steps matched the expected images. Six Status returns and a reopen passed per mode. In two separate return snapshots Kid’s idle pose differed. Both matched poses in the 1.5 recording. [All 20 arrival times](ps1-r25-motion.csv) matched 1.5. Audio sample counts and duration matched. Waveforms differed slightly with no clipping, correlation above 0.998 and RMS differences below 0.001 dB.
- [Both US discs](ps1-r25-cards.txt) matched all 20 title and empty-card snapshots at the two memory sizes. Disc 2 gameplay, populated cards, disc swaps, MiSTer and physical consoles remain unverified.

## Private reproduction

Use the [R24](PS1_FIGURES_R24.md) BPS names or rename the identical extracted 1.5 patches in a private working copy. Set SRC to this source directory. Use absolute paths for R24, BIN1, BIN2 and WORK. Start with an empty WORK outside Git.

```sh
set -e
cd "$WORK"
python3 "$SRC/ps1_heading25.py" "$R24" "$BIN1" "$BIN2" build
python3 "$SRC/test_ps1_heading25.py" "$R24" build "$BIN1" "$BIN2"
python3 "$SRC/package_ps1_heading25.py" build .
python3 "$SRC/test_ps1_package25.py" build Chrono_Cross_1.5_Heading_Test.zip "$BIN1" "$BIN2"
```

Compile [the wheel recorder](capture_ps1_wheel25.cpp) like capture_ps1_font.cpp using both [trace cores](PS1_FONT_TRACE.md), with executables wheel2 and wheel8 in WORK. ORIGINAL, BASE and TEST are private, absolute Disc 1 CUE paths.

```sh
for dir in stock base R25; do
  mkdir "$dir"
  cue="$ORIGINAL"
  if [ "$dir" = base ]; then cue="$BASE"; fi
  if [ "$dir" = R25 ]; then cue="$TEST"; fi
  for n in 2 8; do (cd "$dir" && "../wheel$n" "G$n" "$cue"); done
done
python3 "$SRC/test_ps1_wheel25.py" stock base R25
python3 "$SRC/chart_ps1_heading25.py" stock base R25 .
```

For additional traces, follow the [menu capture](PS1_NATIVE.md) and [race](PS1_SPEED15.md) instructions in independent folders. STOCK points to the US trace directory. PRIOR and ACTIVE are capture roots with trace, still and H2/H8 counts. Use G2/G8 for game, H1/H2/H8/H9 for title, H2/H8 for returns and C2/C8 for races. Put races at the root of each run.

```sh
python3 "$SRC/test_ps1_live_title25.py" "$STOCK" "$PRIOR" "$ACTIVE" "$PRIOR" live.csv
python3 "$SRC/test_ps1_title_motion25.py" "$PRIOR" "$ACTIVE" "$PRIOR/trace" "$ACTIVE/trace" motion.csv 19
python3 "$SRC/test_ps1_cards25.py" "$STOCK" "$PRIOR/trace" "$ACTIVE/trace"
```
