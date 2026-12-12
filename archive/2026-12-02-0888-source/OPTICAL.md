# Type 112 menu lettering and numbers

December 12, 2026 · Private US two-disc test · Branch `0888-menu-optical-120`

This continues [Type 56](ALPHABET.md) from the two pinned December 2 Lighter Pixel Font BPS files. It includes the Main HP, slash and ACC/AGL anchor changes. It leaves the Status placement prototype, Equipment list rules and the 0.999M freeze diagnostic separate. No clean game images are required to reproduce this patch-level evidence.

## What changed

I reviewed 40 combinations of five stroke weights, two capital M joins, two treatments of m/W/w and two treatments of i/j. All 40 had distinct rectangle sets. Five needed too much space for the new code. I chose 112 from the remaining 35 for the stronger left stems on Equipment and the open middle of M in MAG. and M.RES. The decision is visual. The other choices and measured results are in [the trial log](type112-passes.json).

| Native letter ink, summed across A–Z and a–z | December 2 | Type 56 | Type 112 |
| --- | ---: | ---: | ---: |
| Five-pixel face | 818 | 708 | 834 |
| Seven-pixel face | 975 | 836 | 1,029 |

Both faces change 38 letters each relative to Type 56. The two-pixel outside stems of M surround a symmetric diagonal. Both sizes keep the original baseline and the Type 56 letter advances. The [glyph ledger](type112-glyphs.csv) gives ink and counter counts for all 124 letter and digit forms. The [optical tests](optical.py) normalize horizontal position before comparing shapes at different starting phases. This exposed exact O/0 and B/8 matches and changed openings in 2 and 4 under compression. The new zero has opposite square corners. The tall 8 has a narrower top and 4 has a more open triangle. The five-pixel 2 retains an open left side. A colon gets one additional advance unit below 8/8 to keep timer digits clear.

## Numeric evidence

[Digit fitting](capture_digits.py) verifies the archived ZIPs and reads their comparison grids at 512 × 224. It tries each digit independently at scales 8/8 through 17/8. Every accepted decomposition reproduces the original ink exactly, and every alternative fit must give the same projected result. The [38-field record](type112-digits.json) includes the fitted character, X origin and scale for each digit. Several 1s admit multiple equivalent fits. This establishes a matching model, not the game's dispatch path.

| Screen and source | Fields fitted | Pairs without a clear column | Projected Type 112 |
| --- | ---: | ---: | ---: |
| Main · December 2 Lighter Pixel Font | 24 | 4, in 26, 87, 20 and 87 | 0 |
| Equipment · Menu Text Test parent | 14 | 5, in 26, 87, 42, 89 and 32 | 0 |

The new prefix limits a single five-pixel digit at 11/8 to seven columns. It leaves the advance and draw count unchanged for that operation. The prefix checks the scale, pen, role, ASCII range and terminating byte. It occupies slots 578–591 before the Type 56 setup. The glyphs occupy slots 0–570. This guard is based on the draw arguments, so it also applies to matching single digits outside the observed stats. In particular the final 3 in 243 can lose a pixel on the right. Confirm slash balance and right edges in captures. The single recovery value, time, currency and star count were not included in the 38 fields.

## Verification

[Output readback](type112-tests.txt) covers both exact BPS files. Each passes full generated-source CRC difference checks, 112 changed sectors, standard, expanded and staged module comparisons, 24,000 host Status layouts, 16 synthetic RAM plans, 4,352 party code cases, and CPU traces for both drawing modes. The synthetic source still relies on the two inferred sectors documented for Main HP. No clean-disc replay, emulator, GPU, instruction cache or hardware test was run.

- Each optical pass measures 192 samples in both roles at 6/8 through 10/8. That gives 76,800 string measurements over 40 passes. The log's three per-scale fields count pairs lacking a blank column, pairs touching on the same row, and rectangle draws.
- 148 entries come from recovered strings or fragments and 44 are stress samples. This adds the archived plural Main heading, Weapons, four allocation commands, confirmation choices and other fragments. Screen assignments are for review. The 56 chapter fragments still need display-path confirmation.
- Type 56 has eight contacts in the expanded timer tests. Type 112 has zero in the 1,920 sampled cases. All 15 frame choices fit at 8/8 or above. The 11,904 alphanumeric checks span both roles, 12 scales and eight phases. They require connected strokes, stable counter counts and unique letter/digit masks within each role and scale. These are necessary checks, not proof of legibility.

## Reproduce

Use Python 3.11+, system liblz4 and Pillow for the archived image reads. Set DISC1 and DISC2 to the original December 2 US BPS paths. INPUTS holds both original ZIPs and the extracted Lighter Pixel Font folder named after its ZIP. Run in this folder.

```sh
python3 optical_report.py "$DISC1" "$DISC2" proof112
python3 capture_digits.py "$INPUTS" digits.json
python3 build_menu_type.py "$DISC1" "$DISC2" test112 --optical
python3 test_menu_type.py "$DISC1" "$DISC2" test112 --optical
```

## Remaining checks

Obtain native 640 × 240 captures of both US discs at 2 MB and 8 MB. Compare HP and INNATE, three-digit values, long names, populated Equipment rules, Items counts and wrapping, Elements allocation, the Profile title, the Controller suffix, the longest Customize frames, timer and block-selection centering. Check glyphs bypassing the compact helper and any alternate render paths. Verify cold boot, menu return to field, repeated submenu transitions and disc swap before promotion. The test covers samples from nine groups and cannot establish exhaustive live coverage.
