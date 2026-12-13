# PS1 Layout R5 · Letter spacing and 480i comparison

Private US 240p candidate based on [R4](PS1_LAYOUT_R4.md). R5 retains R4's
vertical positions and native texture cells. The 480i companion stays at R2.

## Horizontal spacing

The original lowercase t has a horizontal bearing of −1. Its crossbar could
touch the preceding letter at intermediate brightness. The [builder](ps1_tracking.py)
adds one unit before glyph 63. The two measurement routines and their drawing
loops now use the same advance. This covers the encoded and ASCII text routes.
It leaves texture data intact and keeps the original code size. It can affect
other callers of those shared routines. Separately drawn titles, art, icons
and digits may use other paths.

| Indexed host trace | Equipment | Items |
| --- | ---: | ---: |
| Nonempty lines | 405 | 181 |
| Adjacent glyph cells with no blank column in R4 | 467 | 199 |
| Same measure in R5 | 0 | 0 |
| Short word gaps normalized from four to five columns | 46 | 118 |
| Widest increase per line | 5 | 5 |
| Tightest remaining margin to the modeled right bound | 2 | 8 |

[Position traces](ps1-r5-gaps.txt) cover 11,009 commands and 10,423 boundaries.
The [line ledger](ps1-r5-lines.csv) uses exclusive right limits 486 and 501.
Check Equipment slot 251 line 3 and Items slot 6 line 3 first. [Pen tests](ps1-r5-pen.txt)
step all 2,704 ordered alphabet pairs on each route, plus sample strings and
28 chapter pairs. They check string measurement, placement, controls and
retention of the original glyphs. 106 within-word boundaries involving M
already had the expected gap. [Pixel estimates](ps1-r5-pixels.txt) cover
42 within-word letter pairs from five samples. At cutoffs 64, 88 and 112,
three contacts involving ut and yt became zero. Both versions had zero at
128 and 156. The 666 geometry cases do not imply 666 visible collisions.

## Vertical alignment

[Pixel registration](ps1_vertical.py) uses the two archived US 480i references
in the repository. The 640 × 480 presentation is reduced to its 512 × 448
active grid by discarding repeated rows and columns. Each R5 output row
occupies two reference lines. The archived image offset is +1 X and +4 Y.
The measurement is the final bright line, tested at 11 cutoffs from 136 to
176. Negative means higher. Absolute presentation phase still needs capture.

| Compared region | R5 last bright line minus archived 480i, in 480i lines |
| --- | ---: |
| Main names Kid and Miki, first Equipment description | −1 |
| HP label, slash and values | −1 |
| INNATE | 0 |
| Stat labels, values and Equipment recovery caption | −1 |
| Silver Swallow and Mythril Mail | −5 |

The [card record](ps1-r5-vertical.txt) covers 109 label, slash and number
rectangles across the three Main cards and Serge in Equipment. Of 83 repeated
cells, 82 matched at cutoff 156. Miki's MAG digit 3 differed by two edge pixels.
The Equipment M.RES. label retains the older .888 position two columns left
of the registered stock crop. Its Y position follows the other stats.
Body letter counts exclude descenders and punctuation. The masked y in the
armor line uses the same glyph from the description in that frame.

A full-row downward shift would put the bright baseline half a 240p row
below the reference. R5 keeps the existing alignment. The two-row lift for
equipped names avoids overlap for a 20-line tail. With no lift it crosses the
divider by two output rows. A one-row lift still overlaps by one. The current
tail ends immediately above the divider.

[Packet comparisons](ps1-r5-origins.txt) use the 480i R2 companion for
geometry outside the archived crops. In 128 position fixtures per menu group
the ordinary top rounds to the same or preceding reference line. These are
synthetic coordinates. The indexed Items origins are unchanged. Equipment
continuations start 4 and 8 output rows lower than the half-height original
because R3 increased pitch from 8 to 12 to avoid intersecting descriptions.
Host command positions cannot prove which text is visible in a live menu.

## Disc scope and caveat

Both [rebuilds](ps1-r5-rebuild.txt) agree. [Synthetic replay](ps1-r5-disc.txt)
checks the full patch CRC difference, sector parity, both compressed overlays
and direct and expanded copies. The R4 BPS files copy clean LBAs 934 and 935
into 944–945 and 5125–5126. They do not contain independent parity bytes for
these two source sectors. R5 infers their payloads from the two staged code
copies with the adjacent Mode 2 Form 1 subheader. This is a new assumption.
The private package includes [verify_r5.py](verify_r5.py), a read-only input
check. It compares both full clean hashes, source CRCs, patch hashes and both
inferred sector hashes. [Synthetic mutation tests](ps1-r5-preflight.txt)
exercise the sector checks. If either input fails, retain R4.

Both BPS files target clean US single-track BINs directly. No clean application,
GPU, emulator or hardware test has run here. Check timing, fades, 640 × 240
presentation, long labels, actual controller text, multiple submenu and field
returns, save/load and disc transitions on 2 MB and 8 MB before promotion.

## Reproduce

Use Python 3 with assertions enabled, NumPy, liblz4, FFmpeg and Node with sharp.
BASE contains the verified R4 240p and R2 480i pairs as produced by the R4
builder. LIGHTER1 and LIGHTER2 are the pinned December 2 inputs. Use new
output paths outside the repository.

```sh
python ps1_tracking.py "$BASE" "$OUT"
python ps1_tracking.py "$BASE" "$REPEAT"
diff -qr "$OUT" "$REPEAT"
python test_ps1_tracking_disc.py "$BASE" "$OUT" "$LIGHTER1" "$LIGHTER2"
python test_ps1_preflight.py "$BASE" "$OUT"
python test_ps1_pen.py "$BASE" "$OUT"
python test_ps1_tracking.py "$BASE" "$OUT" "$LEDGER"
python test_ps1_vertical.py "$BASE" "$OUT"
python ps1_tracking_pixels.py "$BASE" "$OUT" "$PRIVATE"
python ps1_vertical.py "$OUT" "$PRIVATE"
node ps1_tracking_sheet.cjs "$PRIVATE"
node ps1_vertical_sheet.cjs "$PRIVATE"
```
