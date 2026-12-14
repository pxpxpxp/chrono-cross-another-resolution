# R20 · Continue and memory card lettering

[Previous build](PS1_PRELOAD_R19.md) · [Build and test log](ps1-r20-checks.txt) · [Prompt captures](ps1-r20-prompts.csv) · [Cold boots](ps1-r20-timing.csv) · [Letter samples](ps1-r19-letters.csv) · [Menu samples](ps1-r19-panels.csv)

Private US hardware test candidate. R19 remains the fallback. There is no release change.

## Visible correction

R19 took rows 0, 2, …, 12 of a 15-row source when rendering seven rows on the title card screen. In SELECT that dropped most of the bottom of E and the entire horizontal foot of L. In SLOT 2 it removed most of the base of 2. R20 uses rows 1, 3, …, 13. All positions, destination dimensions, glyph art, colors and draw counts stay fixed. The gap above the dot in the empty-card exclamation point also returns.

| Bright pixels on last row | US 480i | R19 | R20 |
| --- | ---: | ---: | ---: |
| E | 7 | 2 | 7 |
| L | 6 | 1 | 6 |
| 2 | 6 | 2 | 6 |

Measured on RGB565 frames at green ≥ 40/63. On both US discs at 2 and experimental 8 MiB, all 11,280 placements across 240 sampled frames retained the stock X coordinates and halved Y edges. On the last frame of each set the corrected bright masks matched the odd source rows. Three columns still separate USE and the dots.

The [converter](ps1_card20.s) reuses the disabled R16 substitution block. The old call had already been removed. The shortcut keeps the constants initialized by the prologue. The dispatch at 801f57b0 retains the stack store in its delay slot. The first trial branched off the path for untextured packets and had no effect. Only the corrected textured path passed. The helper checks the nine-word quad, opcode, palette, source height and output height, then increments only the two upper V coordinates in the emitted copy. The rule applies to other title text with the same packet characteristics. Populated-card prompts remain unobserved.

## In-game review

PCSX-ReARMed interpreter with HLE and PEOPS. The 512-wide menus and 640-wide card screens were measured before 4:3 presentation. Disc 1 was used for gameplay. Temporary name and inventory tests edit disposable RAM. No saves were written.

- Each Main sweep includes all 3,844 directed pairs of A–Z, a–z and digits, including repeats. Each of 778 six-character names per boot was matched to GPU commands. In R19 both memory modes had identical ink for all 4,668 placements and retained the union of each two source rows. The sole tracking adjustment was the existing lowercase t correction. Stock had 42 touching pairs before t. The minimum R19 gap was one column on shared ink rows. M and m had three stems in all 90 and 74 occurrences respectively. Lowercase y reaches row 44 while M and m end at 42.
- R20 reproduced the R19 Main name strips, names and retained GPU draws byte for byte in both modes. Another 103 in-game frames per mode matched, including the [inventory selections](ps1-r18-inventory.csv) and the [16 earlier names](ps1-r18-names.csv). All 11 regular 2 MiB scenes matched R19 as well.
- The 15 additional R19 panel checks include both Profiles, Equipment, tinted Elements actions, Customize and both Controller pages. Each memory mode matched 68,473 actual ink pixels. All 1,762 adjacent pairs cleared, including the single-pass tinted path. The dimmed analog trademark ends at x236 and the parenthesis starts at x238. The first three characters of Custom Window Frame start one pixel left of stock while the extra lowercase t space is absorbed. No global centering change.
- The 57 populated or test Key Item selections and equipment 251 yielded 11,553 comparable pairs per memory mode with no contacts. The same 389 descenders intersect the list rules as on stock. Keep the original Mythril Mail baseline. The HP slash retains 6 and 7 columns of clearance with 9 before INNATE in the starting Serge sample.
- Host checks on both R19 patches covered 405 Equipment and 181 Items lines. R20 preserves those menu modules. Remaining optical cautions include the small enclosed spaces in a and s at threshold 112 and faint numeral-edge contacts for 27, 35, 39 and 92 in the recovery analysis. These are host threshold observations. The enabled analog state and all possible dynamic strings have not been verified.

## Loader and limits

Both R20 standalone patches rebuilt identically from the corresponding R19 patch plus clean US disc. The extracted package verified full target SHA-256 and CRC, including input checks at 934, 935 and 953. Only nine disc sectors per target changed from R19, including overlay copies and packing metadata. The resident preload code is untouched. The 936 loader guard cases use host instruction stepping and stubbed CD calls.

The 11 cold boots reproduced R19 timings and sector-read logs byte for byte, including a forced missing prefix on each disc. With X at step 1845 the 2 MiB slot prompts took 68 and 67 steps and the 8 MiB prompts took 69 on both. Early 8 MiB confirmation still took 92 steps. R19's opening movie tradeoff remains. Six Status visits, field returns and a reopen completed per memory mode. Hardware, MiSTer, real saves, disc swaps and Disc 2 gameplay remain open.

## Reproduction

Run with assertions enabled from this directory. Use an empty working folder outside the repository. All images, patches, raw traces, emulator outputs and generated comparison pages stay private.

```sh
python test_ps1_preload19_guards.py "$R18" "$R19" "$BIN1" "$BIN2"
python ps1_card20.py "$R19" "$BIN1" "$BIN2" "$WORK/r20"
python package_ps1_card20.py "$WORK/r20" "$WORK/private.zip"
unzip "$WORK/private.zip" -d "$WORK/check"
python "$WORK/check/verify_r20.py" "$BIN1" "$BIN2"
```

For trace replay, use the instrumented cores from [the font audit](PS1_FONT_TRACE.md) and [clock setup](run_ps1_preload19.sh). The workspace contains the unpacked R19 pair in build. A1 is stock Disc 1, R2 and R8 are the two memory modes. Under WORK and WORK/v20 respectively, run the following on the R19 and R20 CUEs.

- [Pair harness](capture_ps1_pairs19.cpp) runs from pairs/KEY with arguments KEY and the absolute CUE path. Only WORK needs the stock A1 run.
- [Control harness](capture_ps1_controls19.cpp) runs from controls with the same arguments. Use [preflight](capture_ps1_preflight18.cpp) from compare, items and tight with no flag, --items and --tight respectively. Use the standard 270-step branch for both memory sizes by changing the first if(expanded) run to if(false) run in the private preflight copy.
- In v20 use [the font harness](capture_ps1_font.cpp) in title mode with H1/H2 for Disc 1/2 at 2 MiB and H8/H9 for Disc 1/2 at 8 MiB. Use game mode with G2 and G8 on Disc 1. Run [the return harness](capture_ps1_native.cpp) as H2/H8, selecting the normal name-entry timing in both modes as above. Use the R19 timing rows in the clock setup, keeping the original L-prefixed reference logs and recording the new runs in v20/bench with prefix Z.

```sh
python test_ps1_pairs19.py "$WORK" "$WORK"
python test_ps1_controls19.py "$WORK" "$STOCK_TRACE" "$R19_TRACE" "$WORK"
python test_ps1_card20.py "$WORK/v20" "$STOCK_TRACE" "$R19_TRACE" "$R19_CLOCKS" "$R19" "$WORK"
python review_ps1_card20.py "$WORK" "$STOCK_TRACE" "$R19_TRACE" "$WORK/private.html"
python chart_ps1_card20.py "$STOCK_TRACE" "$R19_TRACE" "$WORK/v20/trace" "$WORK/card.png"
```
