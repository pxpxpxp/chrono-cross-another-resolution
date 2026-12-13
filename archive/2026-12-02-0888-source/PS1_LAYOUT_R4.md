# PS1 Layout R4 · Align mixed-height lettering

Private 240p experiment for both US discs. This builds directly from the
December 2 .888 Lighter Pixel Font pair. The 480i companion retains R2.
The Type 128 line remains separate. For R3 and its original tests use
[20974c2](https://github.com/pxpxpxp/chrono-cross-another-resolution/tree/20974c206dfce3e2c50e811162e781f8ea3a3cdb).

## What shifted

R3 gave bright emphasis to source rows 0, 2, …, 14 of a 15-row M and
1, 3, …, 15 of a 16-row d. The last strong stroke could drop a 240p row
even when the two drawing commands started at exactly the same Y.

[The R4 converter](ps1_layout.s) puts the bright stroke on odd source rows
for both heights on native text pages 8 and 10. The even rows draw first at
half the incoming neutral intensity, rounded up. A 15-row cell has eight
underlay rows and seven foreground rows. A 16-row cell has eight of each.
Together these commands sample every source row exactly once. The foreground
can obscure the underlay. Original glyph textures, horizontal positions and
spacing, HP, INNATE, digits, panel art and R3 Equipment clearance are retained.

Eligible tinted, boosted and capacity-retry glyphs get just the foreground
with their original color. Thin details can still fade or disappear on these
paths. Observed mask checks and active texture windows suppress the change.
The full-brightness shortcut saves ten host steps per normal letter compared
with the first R4 implementation. The converter occupies 2,044 of 2,048 bytes.
Four branches in the unchanged clearance logic follow the relocated output
block. The loader checksum changes with the main module.

## Evidence

| Host measurement | R3 | R4 |
| --- | ---: | ---: |
| Equipment lines mixing primary row choices among letters | 397 / 398 | 0 / 398 |
| Items lines mixing primary row choices among letters | 174 / 174 | 0 / 174 |
| Projected labels with uneven bright endpoints | 4 / 5 | 0 / 5 |
| Cross-line box overlaps in the two description banks | 0 | 0 |
| Smallest gap between lines in those banks, output rows | 2 | 2 |
| Slot 32 host converter steps | 17,952 | 18,195 |
| Slot 35 host converter steps | 8,100 | 8,212 |

- [Line trace](ps1-r4-mixed.txt) measures row choices for 10,449 letters
  across 572 indexed lines with at least one letter. Repeated slots count.
  This is a command property. A mixed line need not have a visible defect.
  [Full trace](ps1-r4-stride.txt) covers all 11,009 commands including
  punctuation. [The alphabet probes](test_ps1_alignment.py) compare both
  packet forms, both pages and both starting row parities, including 1,248
  color probes and a mixed 819-to-820 command fallback.
- [Projection](ps1_alignment.py) registers two hash-checked archived US
  screens. [128 settings](ps1-r4-trials.csv) combine two row choices and
  64 underlay intensities. The fit uses one instance each of 15 letters
  in Equipment slot 35. It minimizes endpoint spread, then mean normalized
  brightness and horizontal edge error against paired-row averages. The
  selected gain of 64 is the low end of the tested range.
- [Five samples](ps1-r4-align.txt) include that description and four
  held-out labels. The last bright row of 51 body letters agrees within
  each R4 sample at all 11 cutoffs from 136 to 176 in steps of four.
  Miki was level already. The diagram uses 156. Tails and punctuation
  are retained in the image but excluded from this metric. The obscured
  y in the armor name uses the same cell from the description. We use
  estimated backgrounds and nearest row sampling. The images are host
  projections. They do not establish live GPU blending or sharpness.
- [Nine menu groups](ps1-r4-samples.txt) each passed 128 synthetic streams.
  These check command behavior and cannot establish every screen or string.
  See also [name bands](ps1-r4-clear.txt), [inventory](ps1-r4-text.txt),
  [bounds and cost](ps1-r4-paths.txt), [rebuild](ps1-r4-rebuild.txt)
  and [synthetic disc replay](ps1-r4-tests.txt).

## Reproduction

Use Python 3 with assertions, NumPy, liblz4, FFmpeg and Node.js with sharp.
R3 is the private R3 240p Disc 1 BPS. TYPE128 is the separate extracted
Type 128 folder. Use fresh output directories outside the checkout.

```sh
python build_ps1_layout.py "$LIGHTER1" "$LIGHTER2" "$OUT"
python build_ps1_layout.py "$LIGHTER1" "$LIGHTER2" "$REPEAT"
diff -qr "$OUT" "$REPEAT"
python test_ps1_layout.py "$LIGHTER1" "$LIGHTER2" "$OUT"
python test_ps1_text.py "$LIGHTER1" "$LIGHTER2" "$OUT" "$TYPE128"
python test_ps1_samples.py "$LIGHTER1" "$LIGHTER2" "$OUT"
python test_ps1_stride.py "$OUT" "$R3"
python test_ps1_clearance.py "$OUT"
python test_ps1_paths.py "$R3" "$OUT"
python test_ps1_alignment.py "$OUT" "$R3"
python ps1_alignment.py "$R3" "$OUT" "$PRIVATE"
node ps1_alignment_sheet.cjs "$PRIVATE"
node ps1_alignment_reel.cjs "$PRIVATE"
```

## Open checks

Apply to matching clean US BINs. Capture the 512 × 224 active menu and
640 × 240 presentation, with matched 480i references. Check the M diagonals,
i dots, long names, colored selection text, memory-card prompts, descenders,
fades, single-pass fallback and adjacent party cards. Confirm timing, field
return, repeated submenu trips, disc change and save/load with disposable
cards on both 2 MB and 8 MB. Clean BIN application, emulator and hardware
verification remain open. No 1.0 designation.
