# R11 · Assigned Elements symbols

Private two-disc test based on [R10](PS1_GRID.md). Keep R10 and R4.
No live R11 run. No change to the .888 textures, R4 glyphs, R5 lowercase
t advance or later layout data. The only intended visual change is the
height and vertical placement of assigned level and quantity symbols.

## What changed

The [renderer](ps1_symbols.s) now fits the experiment inside the existing
2,048 bytes at 0x8018aa00–0x8018b1ff. It uses the existing helper with
updated branches. No virtual probe address, extra drawing packets or new
scratch area. The [builder](ps1_symbols.py) checks the old bytes, updates
the module copies, loader sums and compressed stages. The direct checksum
write is eight bytes because 1007 and 5188 differ elsewhere.

Only opaque modulated FT4s in modes 2 and 7 are eligible. The filter
checks page 13, CLUT 0x3636, color 0x909090 or 0x7a6aa5, mask and window
state, rectangle shape, X 100–191, raw top 160–404, width 5–9 and height
7–12. Top becomes floor((raw top − 7)/2), plus one for height 7.
Full height is a 240p readability exception within each 12-row slot.
X, UV, color, names and neighboring controls stay put in the tests.

[Per-item results](ps1-r11-examples.csv) count bright pixels at 112,
excluding dark outlines. Bounds have exclusive ends. Presentation scales
active X by 1.25 and adds 8 to Y. The × and 5 share the original 480i
and older 0.999e [archive registration](ps1-r10-grid.csv) at 47 seconds.
The R10 and R11 columns below are projections. Level examples use
synthetic inventory. Only the first two have matched archive samples.

| Symbol | ID | Native | R10 | R11 | R11 active Y range |
|---|---:|---:|---:|---:|---|
| × | 10 | 18 | 8 | 18 | 152–156 |
| 5 | 16 | 27 | 10 | 27 | 150–157 |
| − | 2 | 7 | 0 | 7 | 153 |
| Level 2 | 4 | 23 | 16 | 23 | 148–158 |
| + | 1 | 15 | 4 | 15 | 149–157 |
| Level 4 | 6 | 25 | 16 | 25 | 148–158 |

## Checks and limits

* [Host log](ps1-r11-host.txt). Stepped R11 matches the independent
  placement model across [242 rows](ps1-r10-grid-rows.csv), all 20
  [symbol shapes](ps1-r10-grid-shapes.csv), counts 0–99 and levels −7
  to +7. Minimum bright gaps are one column and one row. Outlines can
  touch. Equipment and Items match R10 for 11,009 indexed commands.
  Nine menus passed synthetic streams with both cases. These checks do
  not establish new in-game letter samples. [M/m and J/X/j](PS1_CONTRAST.md)
  retain prior evidence. J, X and j still need registered menu samples.
* Both US patches and the private ZIP reproduced byte for byte. ZIP SHA-256
  `71cd675835199015990ee29b128550af2d0a87ffcdc97bc9ae68dddef61d8100`.
  Two readers agreed on each synthetic replay. Changes relative to R10
  span 43 sectors on each disc. No clean image was available to validate
  inferred sectors 934, 935 and 953. Run the bundled [verifier](verify_r11.py)
  on clean US inputs before applying either standalone BPS.
* Capture the actual SDK command for Tablet ×5 first. The FT4 model
  predicts recovery. Sprites bypass it. Check whether other draws share
  the filter during scrolling and fades. The separate ×1 badge, disabled
  palette, [Single Ally](PS1_ALLOCATE.md) and [roster edges](PS1_SCROLL.md)
  remain open. Test both US discs, 2 MB and 8 MB, repeated returns,
  transitions, timing and hardware before promotion.

## Reproduce privately

Use extracted private packages, the archived 0.999e comparison video,
Python with assertions, NumPy, SciPy, ffmpeg, Node and sharp. Use fresh
output directories. Keep inputs, local chart data, PNG and ZIP private.

```sh
python ps1_symbols.py "$R10" "$R11"
python test_ps1_delay.py "$R11"
python test_ps1_symbols.py "$R2" "$R9" "$R10" "$R11" "$VIDEO" "$OUT"
python test_ps1_symbols_disc.py "$R4" "$R9" "$R10" "$R11"
cmp "$OUT/ps1-r11-examples.csv" ps1-r11-examples.csv
node ps1_symbols_chart.cjs "$OUT/private-grid.json" "$OUT/Chrono_Cross_R11_Elements.png"
python package_ps1_symbols.py "$R6" "$R11" "$OUT/Chrono_Cross_R11_Elements.png" "$OUT"
```
