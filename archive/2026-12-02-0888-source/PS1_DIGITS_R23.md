# R23 · Small menu numeral tops

[Parent R22](PS1_INDENT_R22.md) · [Builder](ps1_digit23.py) · [Checks](ps1-r23-checks.txt) · [Status rows](ps1-r23-status.csv) · [Snapshot differences](ps1-r23-frames.csv)

The upper curves were already broken in the raw R22 Status image before video scaling. Two textured quads draw ten source rows into five output rows. A nontransparent sample on V 21 replaces the sample from V 20. A dark inside edge could therefore take the place of the brightest part of a curve.

R23 changes 11 palette indices on V 21 of the small WIND strip. Where the first shade is 24 and the second is nonzero and below 20, use the nearest level to a 3:1 weighting toward the first. The table shows green levels out of 31 at the affected columns only.

| Digit | R22 | R23 |
|---|---|---|
| 0 | 11 | 21 |
| 2 | 16, 11 | 22, 21 |
| 3 | 19, 11 | 23, 21 |
| 6 | 12, 17 | 21, 22 |
| 8 | 14, 13 | 22, 21 |
| 9 | 11, 19 | 21, 23 |

Digits 1, 4, 5 and 7, lower strokes, transparency, the palette, sprite directory, letter art, large HP digits and code stay as in R22. Time and gold use the same small digits. The [host test](test_ps1_digit23.py) checks both direct and cached graphics, both packed copies and the preserved renderer data on both discs. All ten digits have a continuous bright top at 20/31. All 100 ordered pairs retain their previous shared-row gaps at six thresholds. This includes existing contacts.

## Capture checks

Disc 1 used PCSX-ReARMed with HLE, interpreter and PEOPS in 2 MiB and experimental 8 MiB. Menus here use 512 active columns. The 640-wide card views use a separate path.

- The [GPU test](test_ps1_digit_frames23.py) compared 4,470 small digit draws over 330 samples. All 22 final images matched the predicted changes exactly. Of the 20 changed pixels per Serge Status screenshot, 13 were in the three stat rows and seven in the footer. The [raw clip test](test_ps1_digit_reel23.py) matched all 18,601 changed pixels to the top of a complete digit across 1,920 paired 2 MiB frames including the unused Elements overview. The 15-scene edit uses 1,800 frames. The two Key Items views use temporary inventory flags.
- The [Status comparison](check_ps1_status23.py) checked all 120 frames of each Serge clip against its snapshot. The top rows of the stats are 109, 125, 141 in US 480i and 54, 62, 70 in R23. At green 32/63 the 2 and 6 still touch as in stock. M.RES. starts one column left of stock. Its left and right shared-row gaps are 4 and 5, compared with 5 and 4 in stock. One progressive row remains clear beneath STAMINA RECOVERY. The [INNATE measurement](ps1-r23-gauge.csv) still shows no clear scanline below the gauge on nine cards per mode. Stock has one interlaced line. R23 leaves the gauge alone.
- [Return checks](test_ps1_digit_returns23.py) covered 912 origins per mode, six Status and four Items field trips plus reopens per mode. Einlanzer and Medical Book matched the independent R22 paragraphs on each visit. On both discs in both modes, title choices, two slots and empty prompts match R22. All 11 timing and read traces match, including two injected preload failures. No physical hardware, populated saves, swaps or Disc 2 gameplay were tested.

## Reproduce privately

Use the R22 capture procedure with its previous folder at PREV and a new WORK. Put the verified R22 pair in WORK/base and use a separate OUT. Keep the previous C/items/trace visible under WORK/C/items/trace as the paragraph reference. Record the R23 vfinal and back runs with unchanged labels. For [the reel](PS1_REEL_R21.md) keep the original A1 recordings, run the recorder with the R23 prefix in WORK/footage and use a private copy of the renderer with R21 replaced by R23. Keep all raw inputs, captures and builds private.

```sh
python ps1_digit23.py "$WORK/base" "$BIN1" "$BIN2" "$WORK/build"
python test_ps1_digit23.py "$WORK/base" "$WORK/build" "$BIN1" "$BIN2"
python package_ps1_digit23.py "$WORK/build" "$OUT/private.zip"
unzip "$OUT/private.zip" -d "$WORK/check"
python "$WORK/check/verify_r23.py" "$BIN1" "$BIN2"
# After recording
python test_ps1_digit_returns23.py "$WORK" "$STOCK_TRACE" "$PREV/vfinal" "$OUT"
python check_ps1_status23.py "$STOCK_TRACE" "$WORK/vfinal/trace" "$WORK/footage" "$OUT"
python test_ps1_digit_reel23.py "$PREV" "$WORK"
python chart_ps1_digit23.py "$STOCK_TRACE" "$PREV/vfinal/trace" "$WORK/vfinal/trace" "$OUT/status.png"
```

The two builds reproduced byte for byte, including the ZIP. Checks include clean US input hashes, sectors 934, 935 and 953, BPS hashes, output CRCs and full target SHA-256. Apply each standalone BPS directly to its clean US BIN. Keep R22 as fallback.
