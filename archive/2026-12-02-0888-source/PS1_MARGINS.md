# PS1 Layout R6 · Items panel clearance

Private 240p candidate for both US discs, derived from [R5](PS1_LAYOUT_R5.md).
The 480i comparison build remains R2. No release has changed.

## What moved

The R5 ledger used 501 as the right bound for Items. Frame list 62 actually
starts at X 238 and ends just before 494. Its right wall begins at 491.
At full brightness the last period of the Masamune paragraph crosses that
wall in the host geometry. R6 moves the whole three-line block four columns
left, preserving its common left edge. Only the first line of slot 51 moves
right. This balances the Cray’s Anatomy title without indenting its body.

| Native active grid, right edges excluded | R5 X range | R6 X range |
| --- | ---: | ---: |
| Items 6, line 1 | 246–481 | 242–477 |
| Items 6, line 2 | 246–473 | 242–469 |
| Items 6, line 3 | 246–493 | 242–489 |
| Items 51, heading | 266–415 | 291–440 |
| Equipment 251, line 3 | 288–484 | 288–484 |

The [placement search](ps1-r6-480i.txt) checks 512 possible left edges for
each group. Only 242 and 243 clear both inner walls by at least one column
for slot 6. X 242 gives one column on the left and two on the right.
Heading margins to the outer frame go from 28 and 79 to 53 and 54.
Columns refer to the 512 × 224 active grid before display scaling. Full
640 × 240 presentation phase remains unconfirmed.

## Checks

- [The caller](ps1_margins.py) changes 28 instructions in one overlay block.
  The index advances in the lookup delay slot. The title uses the transition
  from 153 to 154. Button X is recomputed from the panel origin. The color
  comes from the saved neutral value. No artwork, encoding, pen advance,
  bank, button mapping, Y coordinate or converter changed.
- [The border test](test_ps1_margins.py) uses the Equipment call at
  0x801e69f0 and the Items selection prologue. It projects axis-aligned
  graphics records through the installed converter. The graphics engine
  and primitive linker are intercepted. Rectangles include transparent
  texels. [Results](ps1-r6-panels.txt) cover 11,009 cells across 586
  [nonempty lines](ps1-r6-lines.csv), including indexed placeholders.
  Exactly one cell intersected a frame sprite in R5. R6 has zero such
  intersections and at least two columns of right clearance in both menus.
  The Equipment limit of 486 is confirmed. Slot 251 keeps its original X.
- [480i comparison](test_ps1_margins_480i.py) against the pinned R2 companion
  preserves the raw UVs and Y of all 4,005 Items glyphs. Doubling the
  converted Y gives the same top for 3,989 and one line higher for 16.
  This measures command origins. It cannot establish final CRT registration.
- [Pixel check](ps1_margin_pixels.py) samples the last four letters and period
  from the registered Equipment reference. Both panels use the same vertical
  texture strip. Items starts six texture rows lower and ends six earlier.
  [Five cutoffs](ps1-r6-pixels.txt) show one to three shared bright samples
  in R5 and zero in R6. The private figure highlights the overlap at 88.
  This is a host projection of a short crop. No Items framebuffer was available.
- [Input traces](ps1-r6-cursor.txt) step 360 paired prologue-to-input fixtures
  and 64 slot 62 button pairs with injected inventories. The two labels retain
  four columns of clearance. [Code](test_ps1_margins_cursor.py) stops after
  polling the no-input path. No menu exit or disc transition is simulated.
- [Rebuild](ps1-r6-rebuild.txt) and [generated-source replay](ps1-r6-disc.txt)
  cover the two private BPS streams, byte mapping, parity, CRC differences,
  both direct copies and both staged overlays. [Input verifier](verify_r6.py)
  reads each clean BIN and checks the patch, image, sectors and full target CRC.
  It hashes the output in memory without writing an image. [Two independent
  BPS readers](ps1-r6-input.txt) agreed on both synthetic output hashes.

## Next pass

Carry R6 forward. The two inferred source sectors 934 and 935 inherited from
R5 still require confirmation. If the input check fails, keep R4. No clean BIN,
emulator or hardware result is claimed. Prioritize matched captures of Items
6, 51, 62 and Equipment 251 if available. Check submenu and field returns,
fades, disc change and saving on 2 MB and 8 MB. Without runtime inputs,
look for an untested text path in Elements, Profile or Customize, or the
Controller suffix. Preserve the original glyphs and the R5 lowercase t change.
Keep 0.999M and public releases separate.

## Reproduce

Use Python with assertions enabled, NumPy, FFmpeg, liblz4 and Node with sharp.
R4 contains the R4 240p and R2 480i pairs. R5 contains the pinned R5 BPS pair.
LIGHTER1 and LIGHTER2 are the December 2 .888 inputs. Use fresh private output
paths. Keep BPS, image data, projected pixels and game files outside Git.

```sh
python ps1_margins.py "$R5" "$OUT"
python ps1_margins.py "$R5" "$REPEAT"
diff -qr "$OUT" "$REPEAT"
python test_ps1_margins_disc.py "$R5" "$OUT" "$LIGHTER1" "$LIGHTER2"
python test_ps1_margins_input.py "$R4" "$OUT" "$LIGHTER1" "$LIGHTER2"
python test_ps1_margins.py "$R5" "$OUT" "$WORK/lines.csv" "$WORK/boxes.json"
python test_ps1_margins_cursor.py "$R5" "$OUT"
python test_ps1_margins_480i.py "$R4" "$OUT"
python ps1_margin_pixels.py "$R5" "$OUT" "$WORK/pixels.json"
node ps1_margin_sheet.cjs "$WORK/pixels.json" "$WORK/boxes.json" "$WORK/items.png"
```
