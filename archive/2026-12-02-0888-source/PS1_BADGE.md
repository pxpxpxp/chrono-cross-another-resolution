# R12 · Elements ×1 badge

Private US 240p test from [R11](PS1_SYMBOLS.md) at 9c5f17b. Keep R11 and R4.
No release changes. The archived video supplies only the original references
here. All R11 and R12 pixels and timings in this checkpoint are host results.

## Placement and sampling

The ×1 **before** Tablet belongs to USFO cell 96, separate from R11's
right-side ×5. [Three matches](ps1-r12-badge.csv) locate the badge at
zero displacement within the archived 480i pane. Fitting uses the US R2
template, red 152 for selected and mean 140 elsewhere. Coordinates refer
to the registered 512-wide grid. Active Y halves the original, rounded down.
Presentation uses X × 1.25 and Y + 8. Ends are exclusive.

| Row | Video (s) | Match Dice | Original XY | R11 and R12 XY | 640 × 240 origin | Name end X |
|---|---:|---:|---|---|---|---:|
| Use | 45.5 | .9887 | 335, 47 | 334, 23 | 417.5, 31 | 394 |
| Allocate | 47 | .9679 | 335, 95 | 334, 47 | 417.5, 55 | 394 |
| Assigned | 47 | .9769 | 80, 301 | 79, 150 | 98.75, 158 | 139 |

Keep the one-column left adjustment. It preserves the original right edge
after the R5 lowercase t advance. The gap from badge ink to the T on their
closest shared scanline increases from one to two columns without moving
the 16 × 8 cell. A fixed cell gap alone misses the issue.

The [renderer](ps1_badge.s) uses the original page 8 texture. On the
single-sample path only, after rectangle validation, it matches the exact
CLUT and UV endpoints 0x2c2083b3 and 0x94c3. It shortens the bottom UV by
one row instead of advancing the top. Primary samples become 0,2,…,14.
Across the inverse × the original five rows contain 2/2/1/2/2 dark pixels.
R11 shows 2/2/0 and R12 shows 2/1/2 at 75% of the local peak. Those five
dots are separated. Verify readability and the numeral's altered shading
on a display. No new packet, texture, letter edit, X or Y change.

The match follows the asset across modes, including reconstructed FT4s,
converted sprites, boosted and tinted single draws and capacity fallback.
Ordinary two-pass neutral draws keep R11 sampling. Mask/window exclusions
remain. The disabled palette 0x2c60 bypasses the fix. Check live VRAM,
texture phase and fades. The 2,048-byte loop and 192-byte helper still
fit. V0 includes the tag until emission, and the helper preserves the
masked page and CLUT in t7 and t8 through the names path.

[561 synthetic rows](ps1-r12-rows.csv) cover five different name fixtures,
five list routes and 11 selections. Both converter modes agree. Minimum
gaps are one column to the name, one to the right symbols and one bright
row to the previous line. [Host checks](ps1-r12-host.txt) include
2,430 streams targeting the badge and exclusions, nine menu groups,
11,009 unchanged indexed Equipment and Items commands and delay checks.
M/m and the remaining J/X/j capture gaps retain [prior evidence](PS1_CONTRAST.md).

## Separate placement finding

[Header trial](ps1-r12-header.csv) and [suffix trial](ps1-r12-suffix.csv)
extend the [allocation investigation](PS1_ALLOCATE.md). In 42 synthetic
combinations of seven target labels and six colors, five show shared ink
and two have bright overlaps (Single Ally over black or blue). None of
the 16 shared color shifts from −4 to +11 clears all ink. Moving the
whole header together preserves the relative positions of Lv, digits,
sign and target. The host trial changes only those six arguments.

| Header Y | Shared cases | Bright cases | Smallest clear rows | Rows above ink from supplied panel origin |
|---:|---:|---:|---:|---:|
| 172 | 5 | 2 | −1 | 4 |
| 171 | 0 | 0 | 0 | 3 |
| 170 | 0 | 0 | 1 | 2 |

**No header change in R12.** The margin measures from the supplied Y 168,
with the border unknown. Check the actual border, sign, draw order and
reachable metadata before considering Y 170. The sign uses the inferred
suji origin. The union of digit probes is conservative. A synthetic
description also has four faint pixels in common with the tag. Moving
the header leaves these alone. The earlier roster edge case stays open.

## Private reproduction

Use extracted private packages, the archived 0.999e comparison MP4, Python
with assertions, NumPy, SciPy, liblz4, ffmpeg, Node and sharp. Keep media,
pixel arrays and builds outside the checkout. Use fresh output paths.

```sh
python ps1_badge.py "$R11" "$R12"
python ps1_badge.py "$R11" "$REPEAT"
diff -qr "$R12" "$REPEAT"
python test_ps1_badge_streams.py "$R11" "$R12"
python test_ps1_badge.py "$R2" "$R9" "$R11" "$R12" "$VIDEO" "$OUT"
python test_ps1_badge_header.py "$R11" "$R12" "$OUT"
python test_ps1_badge_disc.py "$R4" "$R9" "$R11" "$R12"
for csv in ps1-r12-*.csv; do cmp "$csv" "$OUT/$csv"; done
node ps1_badge_chart.cjs "$OUT/private-badge.json" "$OUT/Chrono_Cross_R12_Badge.png"
python package_ps1_badge.py "$R6" "$R12" "$OUT/Chrono_Cross_R12_Badge.png" "$OUT"
```

Both BPS files and the private ZIP reproduced byte for byte. ZIP SHA-256
`e5128fc3c8e902c00dcd05b3184c506e1a4d01372e88a864542f408e463f10a7`.
Two readers agreed on each synthetic disc. Direct, cached and compressed
copies checked. Each synthetic delta from R11 covers 43 sectors. Check
clean US images with [verify_r12.py](verify_r12.py) before applying.
LBAs 934, 935 and 953 remain inferred. No clean image, live emulator,
2 MB or 8 MB returns, fast-load timing or hardware result this pass.
