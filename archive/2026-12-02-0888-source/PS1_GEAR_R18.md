# R18 · PS1 equipment headings

[Builder](ps1_gear18.py) · [37 comparisons](ps1-r18-gear.csv) · [Test log](ps1-r18-checks.txt) · [R17 fallback](PS1_CAPTIONS.md)

The R15 redraw carried into R17 made these headings a row taller and moved their left edges three to four columns right. R18 fits the original US art to 240p and restores the original sprite origins and widths. Coordinates below use the native 512-column menu. Equipment side labels start eight 240p rows below their Status positions.

| Heading | R17 side X | Original and R18 side X | Status Y, 480i → 240p | List X | Source width |
|---|---:|---:|---:|---:|---:|
| Weapon | 78 | 74 | 198 → 99 | 285 | 46 |
| Armor | 80 | 77 | 246 → 123 | 289 | 36 |
| Accessories | 78 | 75 | 294 → 147 | 286 | 71 |

The 15 directory entries cover both menus and the separate plural ending. The builder reads the matching US 4-bit artwork and palette from each clean disc. It pairs consecutive rows and adjusts the reduced strokes to leave space beside the blade and helmet, separate the double s and preserve the dot over i. The blank last scanline of Accessories is omitted. Both texture phases carry identical ink. The shared Elements region stays intact.

All three list titles start on original line 45, rounded to 22. The last s in Weapons starts at X 331. It uses its own four-row copy at Y 23 to align with the other lowercase letters. Independent rounding of its original line 48 would place it one row low. This is a deliberate exception at 240p. A first pass lost separation in Accessories and encroached on the helmet. A second left too little clearance at the W. Only the third fit is packaged.

## Evidence

* Both clean US BINs passed SHA-256 and sectors 934, 935 and 953. The independent rebuild produced identical BPS and ZIP bytes. The [host test](test_ps1_gear18.py) checked both stored copies, packed stages, allowed changes and parity. The font, menu renderer, overlay and loading code are unchanged from R17. No speed measurement was made.
* The [live test](test_ps1_live_gear18.py) uses Disc 1 PCSX-ReARMed captures with HLE, interpreter and PEOPS. Each of 10 views contributes three side labels. Seven views also show a list heading. All 37 fixed rectangles had lower mean absolute RGB error, averaging 64.18 in R17 and 17.93 in R18 on a 0–255 scale. Compare the unshifted 240p crops to the average of each pair of original scanlines including the surrounding background in the box. Each occurrence has equal weight. This measures image similarity. Readability and 480i detail still require visual judgment.
* All opaque heading samples in the original and R18 matched the intended palette and coordinates. The 2 MiB comparison checked 16 paired views and 990 paired frames across six clips. No change outside the heading boxes, including Mythril Mail and its rail. Initial party, six field returns and party reopen were identical. Some views use within-build state branches and temporary accessory IDs 204, 219 and 225. No saves were written.
* A continuous experimental 8 MiB Disc 1 run passed six Status visits, returns and a reopen. An earlier generic input script stopped at name entry in 8 MiB. Its purported Equipment image was excluded. A separate cold boot with the expanded-memory timing reached all three equipment lists. Their side and list ink matched. Both discs passed Continue and empty-card checks in both memory configurations. Disc 2 gameplay, swaps, occupied cards, MiSTer and physical hardware remain unverified.

## Repeat privately

Set SRC to this directory. Supply the pinned R17 pair in r17 and clean US MODE2/2352 images in DISC1 and DISC2. Apply each output BPS directly to its clean source. Keep the game data, test captures and packages private.

```sh
python3 "$SRC/ps1_gear18.py" r17 "$DISC1" "$DISC2" r18
python3 "$SRC/test_ps1_gear18.py" r17 r18 "$DISC1" "$DISC2"
python3 "$SRC/package_ps1_gear18.py" r18 Chrono_Cross_PS1_Layout_240p_R18_Both_Discs.zip
```

Follow the [R15 capture setup](PS1_HEADINGS.md) and [R16 trace setup](PS1_NATIVE.md). Also compile [capture_ps1_gear18.cpp](capture_ps1_gear18.cpp) against the 2 and 8 MiB cores as refs2 and refs8. Use fresh output directories, absolute CUE paths, and the prior TITLE trace folder containing A1 and the F1 control. The D and F capture prefixes here refer to the R17 and R18 CUEs passed below.

```sh
mkdir refs pair checks
(cd refs && ../refs2 A1 "$STOCK" && ../refs8 K1 "$R18")
(cd pair && ../capture D "$R17" --headings && ../capture F "$R18" --headings)
(cd checks && ../sweep8 H8 "$R18")
(cd checks && ../audit2 H1 "$R18" title && ../audit2 H2 "$R18_DISC2" title)
(cd checks && ../audit8 H8 "$R18" title && ../audit8 H9 "$R18_DISC2" title)
python3 "$SRC/test_ps1_live_gear18.py" refs pair checks "$TITLE" "$DISC1" results.csv
```
