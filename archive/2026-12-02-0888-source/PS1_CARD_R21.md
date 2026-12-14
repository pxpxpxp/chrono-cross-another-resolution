# R21 · SLOT baseline

[R20](PS1_CARD_R20.md) · [Converter](ps1_card21.s) · [Measurements](ps1-r21-rows.csv) · [Tests and hashes](ps1-r21-checks.txt)

The R20 test checked the feet of E, L and 2 but missed the neighboring S and O. Their bright strokes sat one 240p line below L and T. In the clean US 480i selector all four letters have the same bright top and bottom. Green ≥ 40/63 in the unscaled RGB565 captures gives these inclusive screen rows.

| Screen | SLOT 1, S and O | SLOT 1, L and T | SLOT 2, S and O | SLOT 2, L and T |
| --- | --- | --- | --- | --- |
| PS1 US 480i | 371–384 | 371–384 | 389–402 | 389–402 |
| R20 | 186–192 | 185–191 | 195–201 | 194–200 |
| R21 | 185–191 | 185–191 | 194–200 | 194–200 |

R20 sampled the odd source rows for 15-row cells, while 16-row S, O, C and U still sampled the even rows. The first trial put all four on the odd rows but kept a faint dot on the eighth line. R21 takes only rows 1, 3, 5, 7, 9, 11 and 13. It trims the bottom of the emitted quad by one line. All top and horizontal anchors, advances and original glyph textures remain in place. The title converter checks the command, palette, dimensions and four UV origins. The additional code occupies 120 bytes of the old disabled substitution function. The builder checks the input overlay and rejects direct references to that region.

## Verification

- PCSX-ReARMed HLE interpreter and PEOPS, both US discs, 2 MiB and experimental 8 MiB. Each boot covered both slot positions and both missing-card messages. All 11,280 GPU placements matched the predicted packets. The RGB565 checks use the final frame per view. Each of 16 SLOT labels had two low letters in R20 and none in R21. Changes were confined to S, O, C and U. Each sampled capital and digit spans the same seven bright rows.
- All 11 cold-boot timing and sector logs match [R20](ps1-r20-timing.csv), including two forced preload faults. Usual Continue to slots was 68 and 67 steps on 2 MiB, 69 on both at 8 MiB.
- Disc 1 returned from Status six times and reopened Main per memory mode. Eleven in-game views per mode, including the separate in-game card selector, matched R20 byte for byte.
- Both revisions still build reproducibly. The private R21 ZIP passed the extracted manifest, source hashes, input sectors, patch hashes, full output CRCs and SHA-256. Apply the standalone patches to clean US inputs only. Keep R20 as a fallback. Real saves, hardware, MiSTer, disc swaps and Disc 2 gameplay remain unverified.

## Reproduction

Use the [R20 trace setup](PS1_CARD_R20.md) with the same input timings. Keep the R20 trace and clock folders under OLD and use NEW for R21. In NEW use V instead of Z as the clock file prefix. Keep all game data, captures, ZIPs and BPS files private.

```sh
python ps1_card21.py "$R20" "$BIN1" "$BIN2" "$WORK/r21"
python test_ps1_card21.py "$STOCK_TRACE" "$OLD" "$NEW" "$WORK"
python chart_ps1_card21.py "$STOCK_TRACE" "$OLD/trace" "$NEW/trace" "$WORK/slot.png"
python package_ps1_card21.py "$WORK/r21" "$WORK/private.zip"
unzip "$WORK/private.zip" -d "$WORK/check"
python "$WORK/check/verify_r21.py" "$BIN1" "$BIN2"
```
