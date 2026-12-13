# R17 · Compare the menu lettering to the US 480i original

[Builder](ps1_caption.py) · [Checks](ps1-r17-checks.txt) · [Per-caption measurements](ps1-r17-captions.csv) · [Glyph positions](ps1-r17-origins.csv) · [R16 fallback](PS1_NATIVE.md)

R17 revises 27 rectangles in the resident US menu artwork. In R16 some headings showed just one of each two source lines. On other captions the brighter second draw could replace a thin stroke from the first. Both made the headings look different from text drawn a character at a time.

The builder samples the original strokes through the game's existing palettes. Single-pass headings get matching texture rows. In two-pass areas only the foreground sample changes. Elements and the Controller trademark start on odd screen lines. The first trial paired the wrong rows for those two. R17 uses their physical scanline phase and retains the bottom edge inside each box. Underlined titles keep a dim rule inside the final output row. Ten-line stat labels use weights of 1, 6 and 3 on the preceding, first and second scanlines within the same caption. This puts more weight on the earlier sample without filling a blank pair. The 9-line INNATE badge retains its last row.

No changes to the USFO alphabet, palette, positions, sprite references, renderer, R5 t correction, R14 equipment baselines, R15 headings or R16 menu loading code. The host test compares both stored copies and both packed stages. It checks the full byte differences against allowed regions, checks parity and verifies sectors 934, 935 and 953. Both US BPS files and the private ZIP reproduced byte for byte.

## Alignment evidence

US Disc 1, PCSX-ReARMed, PEOPS, HLE interpreter, 2 MiB. All captures use separate boots per build. Eleven views cover the party, two profiles, Equipment, Elements, Allocate, empty Key Items, Customize, Controller, Load and the in-game card selector. Native in-game output is 512 × 480 or 512 × 240. Card views use 640 columns. The comparisons present these outputs at 4:3.

- All 912 matched glyph origins have 240p Y equal to the original Y divided by two and rounded down. X is identical in 595 cases. The remaining 317 move right by 1–4 columns. The largest offsets are the final t and y of Left Stick Sensitivity. Keep the [lowercase t clearance](PS1_LAYOUT_R5.md). The unmatched third party member is excluded from the glyph comparison.
- The 89 traced caption instances use the same halved origins. The nine M.RES. instances retain the [one-column move left](PS1_PARTY_INK.md) for digit clearance. The left Element heading on Allocate is image-only. Its draw is outside the sampled list. Both halves of the split Allocate / Use Elements title are measured.
- On the saved frame of each view, compare the fixed crop to the mean of adjacent 480i rows without shifting the reference. All 90 instances reduced mean absolute green-channel error. The unweighted average fell from 4.2218 to 2.9718 in 5-bit units. This is a pixel comparison, not a legibility score. M.DEF. went from 3.3351 to 3.3568 in the second trial and to 2.8216 in the final build. No RGB565 pixels changed outside the measured boxes versus R16 in those 11 stills. Selected draw coordinates, UV starts, dimensions and gains match R16 across 15 samples per view.
- At green ≥ 16/31, Serge's 243 / 243 has six blank columns before the slash, seven after and nine before INNATE in all three builds on Main, Status, Equipment and Elements. Preserve that original asymmetry.
- In the separate Status switch recording, bright ink (all RGB channels above 145) spans X 82–90 for M and 94–99 for y in Mythril Mail in all three builds. The original y reaches row 282, one scanline below the two-line rule. R17 reaches the rule at row 140, matching R16. The Status gear panel matches R16 on 150 consecutive frames. The R1 press to the first stable bright Profile line took 126 emulator steps in stock and 71 in R16 and R17. One route only.

## Other gates

Both US discs reached Continue, both card slots and missing-card prompts in 2 MiB and experimental 8 MiB. Disc 1 completed six Status returns and a reopen in each mode. The name grid, four transition checks and additional 2 MiB menu run passed. Some strokes and thin rules still differ at 240p. Full inventories, occupied cards, writing saves, Disc 2 gameplay, swaps, physical consoles and MiSTer remain unverified. Private candidate only.

## Repeat

Use the project dependencies and private R16 pair with clean MODE2/2352 US BINs. Follow [R16 capture instructions](PS1_NATIVE.md) in a fresh output folder with the new CUEs. STOCK contains the original A1 and control F1 menu traces, PRIOR the R16 traces, OUT the R17 traces and CONTROL the R15 transition traces. Each trace folder is the one holding individual recordings. Keep raw recordings and builds private.

```sh
python3 "$SRC/ps1_caption.py" r16 "$DISC1" "$DISC2" r17
python3 "$SRC/test_ps1_caption.py" r16 r17 "$DISC1" "$DISC2"
python3 "$SRC/test_ps1_live_caption.py" "$STOCK" "$PRIOR" "$OUT" "$CONTROL" "$REPORTS"
python3 "$SRC/package_ps1_caption.py" r17 Chrono_Cross_PS1_Layout_240p_R17_Both_Discs.zip
```

The separate [switch check](test_ps1_switch17.py) takes the private recording folder with A7inspect, H7inspect and J1inspect (stock, R16, R17) in indexed Zstandard RGB565 form. It checks identical input timing, the visible armor row and the appearance of Kid's profile. Frame 265 starts a four-frame R1 press. The comparison uses frames 76–555 at 60 Hz and R17 audio.
