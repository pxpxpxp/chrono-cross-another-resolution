# PS1 Layout R3 · 240p

This private US two-disc candidate follows [R2](PS1_LAYOUT_R2.md) at da816204.
The builder still starts from the December 2 .888 Lighter Pixel Font pair.
The original 480i option remains byte-identical to R2. No game image, patch or
archived comparison frame is included here.

## Why the M changed

The R2 image model paired whole rows of the screen. It missed a difference
in the converter. The game draws a 10 × 15 M separately. R2 could fit that
texture to seven or eight output rows depending on the starting Y. The seven-row
case could carry only 14 source samples per column across its two draws.

[The R3 converter](ps1_layout.s) gives eligible odd-height text cells a constant
two-texel step on pages 8 and 10. For M, the shorter pass now reads rows
1, 3, 5, 7, 9, 11 and 13 at 78/128 brightness. The foreground reads
0, 2, 4, 6, 8, 10, 12 and 14 at full brightness. This keeps the last row and
avoids sampling the next cell. The endpoints are exclusive. One draw may hide
pixels in the other. The source texture is unchanged.

The same path admits the exact period and hyphen cells and tracks neutral
fades from 1 through 128. Active texture-window masks or mask-bit checking
observed in the command list suppress the second draw. R2's bounded retry
remains available for a full bank. A retry can still change the weight of text.
State inherited from before the list and the appearance of tinted text need
live confirmation.

## Layout changes

- [Equipment](description_origins.py) uses the two verified continuation
  coordinates from Type 126. The original 340, 356, 372 become 340, 364, 388.
  In 240p this makes 12 rows between starts instead of eight. The same code
  checks both direct and expanded sectors. The staged overlays are repacked.
- [Name clearance](ps1_clearance.s) lifts the five equipped-name bands two
  output rows. It selects mode 3, page 8, palette 0x2c20, X 81 through 215
  and seven possible output origins per slot to include punctuation.
  The check is positional. Other text in these bands could move and a very
  long name outside the selected X interval could split. Verify populated
  states and selection transitions. M has two rows of clearance. The y
  rectangle ends immediately above the divider.
- The neutral 96 × 2 party underline uses 72/128 modulation. Its coordinates,
  HP and INNATE are unchanged. This is a contrast change. A name may still
  touch the rule at the pixel boundary. Faded and tinted rule states can
  look different.

## Host evidence

| Test | R2 | R3 |
| --- | ---: | ---: |
| Equipment description boxes crossing another line | 278 in 82 slots | 0 |
| Minimum Equipment gap in output rows | −2 | 2 |
| Minimum Items gap in output rows | 2 | 2 |
| Equipment and Items commands with two samples | 10,650 | 11,009 |
| Slot 32 host instruction steps | 15,514 | 17,952 |
| Slot 35 host instruction steps | 7,011 | 8,100 |

[The indexed trace](test_ps1_stride.py) follows actual line calls and compares
rectangles in the two output lists. The 278 intersecting pairs include four
punctuation cases that a baseline-distance estimate missed. These are bounding
boxes. Transparency, live slot selection and visible contact are unknown.
All 11,009 commands had the expected sampling sequence in both integer
rounding models. Of these, 4,916 had odd heights, 4,901 gained a row, and
106 represented uppercase M. Original horizontal positions are retained.

- [Rebuild](ps1-r3-rebuild.txt) and [synthetic replay](ps1-r3-tests.txt)
  verify both discs, sector checks, direct, cached and staged readbacks.
- [Indexed samples and fades](ps1-r3-stride.txt), [clearance](ps1-r3-clear.txt),
  [text paths](ps1-r3-text.txt) and [nine groups](ps1-r3-samples.txt) are host
  probes. The 128 streams per group test packets including both cases of
  the alphabet. They do not establish live coverage of those screens.
- [Path checks](ps1-r3-paths.txt) compare the two main modules and step the
  bank retry. Full-brightness text avoids the fade calculation. Both new
  code spans are full. They end immediately before 0x8018a574 and 0x8018b200.
  The suspended and allocation-failure entries are preserved. The instruction
  counts cover conversion of two isolated descriptions, excluding game logic
  and GPU time. Measure the added work on both RAM sizes.
- [Image registration](ps1-r3-view.txt) checks four matching M masks in two
  archived lossless screens and all 23 letter boxes in one description. The
  video also uses the original panel at 55.2 seconds in the private comparison.
  Stock screen coordinates are registered at X +1 and Y +4. The scale of the
  video panel is estimated independently. The projections approximate neutral
  text with a luminance threshold, nearest rounding and estimated backgrounds.
  The obscured tail of y uses the same letter from the description on the
  same stock frame. Unmeasured surroundings use one row from each pair.
  Actual palette transparency, texture filtering, draw order and frame timing
  require matched captures.

## Reproduce

Use Python 3 with assertions, NumPy, liblz4, FFmpeg and Node.js with sharp.
Set OLD to the R2 240p US Disc 1 BPS file, TYPE128 to the extracted private
Type 128 directory and VIDEO to ChronoCross_240p_Menu_Comparison_0999e.mp4.

```sh
python build_ps1_layout.py "$LIGHTER1" "$LIGHTER2" r3
python build_ps1_layout.py "$LIGHTER1" "$LIGHTER2" repeat
diff -qr r3 repeat
python test_ps1_layout.py "$LIGHTER1" "$LIGHTER2" r3
python test_ps1_text.py "$LIGHTER1" "$LIGHTER2" r3 "$TYPE128"
python test_ps1_samples.py "$LIGHTER1" "$LIGHTER2" r3
python test_ps1_stride.py r3 "$OLD"
python test_ps1_clearance.py r3
python test_ps1_paths.py "$OLD" r3
python ps1_reference_cells.py "$OLD" r3 "$VIDEO" private
node ps1_stride_sheet.cjs private
node ps1_stride_reel.cjs private
```

The active raster is 512 × 224. Compare native captures and the 640 × 240
presentation on both US discs, 2 MB and 8 MB. Check party names and HP,
M and lowercase descenders, full inventories, third description lines, fades,
main-to-submenu returns, repeated field returns, disc swap, save and load
using disposable cards. Clean BIN application, emulator and hardware tests
remain open. No 1.0 designation.
