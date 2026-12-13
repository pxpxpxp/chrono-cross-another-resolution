# R7 lettering and private comparison

This continues [R7](PS1_CONTROLLER.md) at 666a5463. The two private US
patches and earlier fallbacks are unchanged. The 49-second comparison
uses archived US frames and host-projected R7 text. It contains no live R7
output. Keep the recording, rendered film and intermediate pixels private.

## What the footage can show

| Start | View | Coverage |
| --- | --- | --- |
| 0:00 | Field | 17 groups including the full title, Menu and the lower stick commands |
| 0:09 | Battle | 17 groups and a pan over the double t |
| 0:19 | Customize | 24 tab-separated fields and the independently drawn stick prefix |
| 0:24 | Items | All three lines of the slot 9 description |
| 0:34 | Equipment | Two equipped names and the slot 35 description |
| 0:44 | Main | Two party names |

The [geometry trace](ps1_r7_compare.py) verifies both disc packages with the
pinned R2, R6 and R7 input checks, including equality of the R7 description
banks. It runs the R2 pen on the restored bank for registration and the R7
pen and converter for the projection. Equipment and Main names use the
registered anchors from R5. The [67 groups](ps1-r7-runs.csv) contain 852
cells including punctuation. X and end are active columns. Y compares
source and output rows before adding a presentation border. The register
of the second part of Left Stick Sensitivity moves from X 105 to 106
because the prefix ends in t. The gap to Stick remains five columns.

All [52 letters](ps1-r7-letters.csv) agree across both isolated pen routes.
The archive provides 820 registered letter instances including eight M and
fourteen m. The uppercase letters E G J U X Y Z and lowercase j q x still
lack registered observations here. The [ink check](ps1-r7-ink.csv)
measures nearest lit edges on shared rows of adjacent same-word letters
before background compositing. All 666 pairs have at least one clear
column at each of four cutoffs adjusted for command brightness. The pen
already separates the rectangles. These readings quantify modeled ink
inside them and cannot establish GPU filtering, final legibility or CRT phase.

## Customize

The [new caller](ps1_custom_rows.py) steps 0x801e8c84, the tab helper
0x801e8b50, the selection fill and the two text paths for the final row.
The fixture injects origin (48,44), mapping and device status. It emulates
the external copy and token routines and intercepts the linker and graphics
engine. [Tests](test_ps1_custom_rows.py) cover the eight single setting
bits, none and all, with each stick prefix and active state. Across 40
states and 7,980 glyphs both value columns stay at 278 and 376. The
smallest right inset in a selected option is nine columns. Digital and
Analog each have a g whose box extends one output row below the selection
fill, matching two source rows. This is not proof of clipping. Inspect the
enabled last row live before changing it. See [results](ps1-r7-letter-checks.txt).

## Reproduction

Use Python with assertions, NumPy and liblz4, FFmpeg, Node and sharp.
Use the extracted private packages and the original 0.999e comparison.
Set OUT to a fresh private directory outside the checkout.

```sh
python test_ps1_custom_rows.py "$R2" "$R6" "$R7"
python ps1_r7_compare.py "$R2" "$R6" "$R7" "$VIDEO" "$OUT"
node ps1_r7_film.cjs "$OUT" "$OUT/Chrono_Cross_Original_vs_R7.mp4"
ffmpeg -v error -xerror -i "$OUT/Chrono_Cross_Original_vs_R7.mp4" -map 0:v:0 -f null -
```

The [film renderer](ps1_r7_film.cjs) uses the left panel only at 74.1,
76.8, 69.0 and 65.8 seconds. It registers the 640 × 480 crop to 512 × 432
and compares the corresponding 216 projected rows. The two existing
WebP references use their 512 × 448 registration. The archived crop
cannot confirm the final 640 × 240 aperture. Backgrounds, icons, panel
art and untraced text use stock context with nearest sampling and estimated
background under moved letters. The y hidden by the armor rule uses the
same letter from the description. Dim and selected cells use median bright
samples with matching UV and dimensions when available, modulated by the
packet color. Letter samples are estimates from compressed footage.

Next seek actual R7 input and menu return checks on both US discs, 2 MB
and 8 MB. Verify clean sectors 934 and 935 first. For more host coverage
follow the window-frame names, Elements or the missing letter samples.
No new patch, release or stability claim.
