# R24 · Small numbers alongside Status lettering

[Parent R23](PS1_DIGITS_R23.md) · [Builder](ps1_digit24.py) · [Results](ps1-r24-checks.txt) · [Two profiles](ps1-r24-status.csv) · [Frame differences](ps1-r24-frames.csv)

R23 repaired the top of six digits. The other four rows still showed uneven stroke weight. The digits touched in STR 26 and STR 20. The 6 lost contrast through its middle and the 3 looked heavy at the bottom left.

R24 fits all ten small WIND numerals by hand using the existing palette, original cell widths and 1's one-column bearing. It keeps the five-row baseline and the original eight-column advance. Thin corners, clear openings on opposite sides of 6 and 9, and two separate holes in 8 make the forms easier to distinguish. Where a foreground sample is removed, the builder clears both texture phases so the first pass cannot leave a dim stroke. No new ink is placed beyond the source coverage. The letter art, HP digits, coordinates, game code and R22 indents stay unchanged. The timer, gold and Equipment values use the same small strip.

## Measurements

The [host checks](test_ps1_digit24.py) compare all 100 ordered pairs at seven green thresholds. At full coverage 50 pairs previously touched. At 16/31 there were 16 contacts. R24 leaves at least one clear column at every tested threshold. This introduces deliberate spacing differences from the US original. Top strokes stay continuous at 20/31.

[Status measurements](check_ps1_status24.py) use the seven labels and fourteen digits per character. The table gives the mean 5-bit green level of pixels at or above 16, a brightness comparison only. Both Disc 1 memory modes gave identical R24 readings.

| Profile | R23 and R24 labels | R23 numerals | R24 numerals |
|---|---:|---:|---:|
| Serge | 20.627 | 22.257 | 20.716 |
| Kid | 20.627 | 22.171 | 20.764 |

All digits in both profiles kept the stock X positions and halved Y rounded down. At 16/31 the 26 gap changed from zero to one, 16 stayed at two and 13 went from two to three. The M.RES. label retains its earlier one-column correction. The [INNATE clearance](ps1-r23-gauge.csv) remains open.

## Verification

- Both US patches reproduced twice from the private R23 pair and clean inputs. The direct, cached and both packed graphics copies agreed on each disc. Output verification included input sectors 934, 935 and 953, both BPS hashes, full CRCs, output SHA-256 and matching ZIPs.
- PCSX-ReARMed interpreter, HLE and PEOPS on Disc 1. A separate temporary [control](control_ps1_digit24.py) suppressed only this digit strip. [Frame checks](test_ps1_digit_frames24.py) reconstructed R23 and R24 from the captured backgrounds and their own VRAM. All 22 snapshots agreed, including 996 newly visible background pixels. The 330 GPU samples had identical placement for 4,470 draws. Both RAM configurations passed six Status and four Items returns with reopens.
- The [clip checks](test_ps1_digit_reel24.py) cover 1,920 paired 2 MiB frames and 22,560 instances of the numerals. All changes matched the expected digit pixels. The two inventory clips in this regression set use temporary RAM flags. The [private viewing edit](chart_ps1_digit24.py) uses only the three Status clips, with original US 480i, R23 and R24 side by side. Its 4:3 full views and integer detail crops come from the native 512-column runs.
- Both discs reached Continue, both slots and empty prompts in 2 MiB and experimental 8 MiB. All 11 timing and read logs matched R23. No populated card, swap, Disc 2 gameplay, MiSTer or physical console test. Keep R23 as fallback. Apply standalone BPS files only to matching clean inputs.

## Private reproduction

Use the [R23 capture procedure](PS1_DIGITS_R23.md) with PREV at its work folder, WORK/base at the verified R23 pair and WORK/C/items/trace pointing to the R22 scrolling inventory reference. Use a separate OUT. Keep images, patches, recordings and temporary controls private.

```sh
python ps1_digit24.py "$WORK/base" "$BIN1" "$BIN2" "$WORK/build"
python test_ps1_digit24.py "$WORK/base" "$WORK/build" "$BIN1" "$BIN2"
python control_ps1_digit24.py "$BIN1" "$WORK/base" "$WORK/blank/nodigits"
```

Use separate patched images. Record the normal vfinal, back and footage runs under WORK. Repeat the Disc 1 G2/G8 game traces and 2 MiB footage with the control under WORK/blank. Use the R24 prefix in both footage directories. Include the A1 reference clips under WORK/footage. Do not use or distribute the control as a candidate.

```sh
python test_ps1_digit_returns24.py "$WORK" "$STOCK_TRACE" "$PREV" "$OUT"
python check_ps1_status24.py "$STOCK_TRACE" "$PREV/vfinal/trace" "$WORK/vfinal/trace" "$OUT"
python chart_ps1_digit24.py "$STOCK_TRACE" "$PREV" "$WORK" "$OUT"
python package_ps1_digit24.py "$WORK/build" "$OUT/private.zip"
unzip "$OUT/private.zip" -d "$WORK/check"
python "$WORK/check/verify_r24.py" "$BIN1" "$BIN2"
```
