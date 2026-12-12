# Pass 56 · Compact alphabet and compressed spacing

December 12, 2026. Private development candidate for both US discs. Branch 0888-menu-type-80 continues the Type 37 work. The patches start with the two pinned December 2 Lighter Pixel Font BPS files and retain the layout 0 party-card HP, slash and stat anchor changes.

## What changed

The original M shared runs with N. Reassigning a shared run in place would have changed both letters. The new builder expands both roles, assigns separate designs and repacks equal rectangles without changing their ink. Both M shapes have full-height outer stems and symmetric diagonal steps. The central join lands one row deeper in the seven-pixel face. The m has three narrow stems. The N has a single diagonal, T is centered and H has a level bar. I has upper and lower bars and a four-unit advance. Lowercase l has a foot. At native scale 45 five-pixel and 44 seven-pixel forms change. The other 15 retain their ink.

Passes 41–80 cover five uppercase M designs crossed with two alternatives each for m, N and W/w. All other letter corrections are shared across the trials. Every trial exercises all 104 letterforms at five scales and eight starting phases. Twenty trials passed the connectivity and uniqueness checks. Pass 56 was a visual choice among the ties for its open middle, equal m arches, lighter N and W joins. This selection is subjective.

## Results

The [40-pass log](type56-passes.json) records the design hashes, combinations, and three numbers per scale. They count adjacent bounds without a blank column, pairs touching on the same scanline and total rectangle draws. The same 156 samples run in both roles at 6/8 through 10/8, for 62,400 string measurements. There are 134 recovered strings or fragments and 22 stress examples. Duplicate instances are retained. Screen groupings are review assignments. In particular the 28 chapter titles and 28 matching descriptions in the graphics bank still need confirmation of the actual display path.

| Same-row contacts in the host model | December 2 | Type 37 | Pass 56 |
| --- | ---: | ---: | ---: |
| Forced 6/8 | 382 | 686 | 0 |
| Forced 7/8 | 164 | 321 | 0 |
| 8/8 through 10/8 | 0 | 0 | 0 |

Each scale covers 312 measurements. The original Type 37 report used a smaller set. The figures here recompute all three versions on the larger set. No sampled adjacent glyphs share a column or touch in the new model. The 15 fitted Customize names stay at 8/8 or larger. Our Favorite Martian reaches the full 136-pixel allowance. The total rectangles per scale fall from 17,532 to 15,968, although some individual strings require two additional runs. This does not establish a speed improvement.

## Drawing code and verification

The two loops read the same packed advances. The low nibble supplies the normal Type 37 advance, the high nibble supplies the December 2 advance below 8/8, with the wider I in both. Below 8/8 the renderer reserves the final column of a letter, digit or selected punctuation cell before applying its one-pixel minimum. Other symbols keep the existing rounding. Glyph height and vertical placement are unchanged. 569 of 626 run slots hold data. The assembly uses slots 592–623 at 0x80193684. Runtime loading and instruction-cache behavior remain unverified.

[Readback and replay](type56-tests.txt) cover the actual output pair. Each disc passed the full generated-source CRC difference, 112 changed sector checks, all helper copies, 4,352 party code comparisons, 24,000 host Status layouts and 16 synthetic 2 MB and 8 MB RAM plans. The CPU stepper executes measurement and the admitted draw loop with load and branch delays. It checks individual packet rectangles for 1,560 sample cases plus 48 full ASCII cases covering both batching states. The test does not execute the game, GPU, cache system or screen dispatch. Original sector evidence has the same two inferred sectors as the Main HP builder.

## Reproduction

Use Python 3.11+ with system liblz4 in this directory. Supply the original December 2 patches in US disc order.

```sh
python3 alphabet_report.py "$DISC1" "$DISC2" proof
python3 build_menu_type.py "$DISC1" "$DISC2" pass56 --alphabet
python3 test_menu_type.py "$DISC1" "$DISC2" pass56 --alphabet
```

The proof folder contains two exact SVG plots and a per-string ledger. Keep the plots and full text ledger local. The archived type56-passes.json is the report from alphabet_report.py. Omit --alphabet on both build and test to reproduce Type 37.

## Before 1.0

Obtain matched native captures for both discs with 2 MB and 8 MB and verify cold boot, submenu transitions, return to field and disc swap. Establish which labels bypass the helper. Inspect actual 640 × 240 clipping, both sides of HP, INNATE, title rules, numeric alignment, the controller suffix, memory-card centering and the remaining item, equipment, element and profile text. Watch for compressed counters, extra draw packets, cache issues and timing changes. The separate Status placement prototype and Equipment rule changes are not installed here. Do not infer that this sample ledger covers every live text instance. Keep 0.999M freeze diagnostics separate.
