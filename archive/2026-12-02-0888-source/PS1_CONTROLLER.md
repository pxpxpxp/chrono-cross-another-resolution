# PS1 Layout R7 · Controller wording and alignment

Private 240p candidate for US discs 1 and 2 based on [R6](PS1_MARGINS.md).
The field and battle titles still start at active X 64. Restoring the stock
wording puts the midpoint of the Field title one column left of the panel
center and Battle four columns right. This retains the original common anchor.
No font, tracking, layout code, Items or release changes.

## Reference and changes

The original US side of the private 0.999e video at 74.1 and 76.8 seconds
shows five messages previously shortened for the compact layout. The Cancel
message also appears on the R3 button row. The [restoration](ps1_controller.py)
fills each record exactly, including LF and NUL. No directory offset moves.

| Visible row | Message | Archived ink end | R6 cell end | R7 cell end |
| --- | ---: | ---: | ---: | ---: |
| Field heading | 107 | 394 | 268 | 398 |
| Battle heading | 118 | 404 | 280 | 410 |
| Cancel | 109 | 351 | 312 | 354 |
| Key Items | 110 | 405 | 360 | 406 |
| Right stick | 117 | 405 | 272 | 410 |
| R3 button | 109 | 371 | 332 | 374 |

All ends are exclusive on a 640-wide presentation. [Measurements](ps1-r7-edges.csv)
compare thresholded stock ink against projected full cells. Each of the
six rows is closer at three cutoffs. The column for the restored 480i pen
runs the R2 companion code on the restored bank, separate from recorded ink.
The 640 × 240 model adds eight rows above the 512 × 224 active grid. Live
display phase is unknown. The [private chart generator](ps1_controller_sheet.cjs)
uses [video samples](ps1_controller_reference.py) and packet positions. Each
title uses estimated grayscale masks from the stock video, including a p
sample from the Field screen for R6. No R7 emulator image is implied.

## Checks

- [Page trace](test_ps1_controller.py) steps 0x801e99f4 through the branch
  to the Field and Battle callers, stopping at 0x801e9a7c. The overlay loads
  the mess resource pointer at 0x800e6968. The fixture supplies the bank at
  graphics offset 0xa0, injects controller state, intercepts the graphics
  engine and linker, and executes the ASCII drawing loop. [Results](ps1-r7-pages.txt)
  cover 32 state combinations and 16 additional cyclic mappings. All 8,584
  R7 cells in the state sweep kept one or five blank columns between neighbors.
  The M in Menu retains five before and one after. Both packet forms clear
  the modeled frame and buttons. Peak combined converter output was 28,468
  bytes. A default Field page grows from 235 to 274 cells. The fixture has
  an enlarged input pool, so real pool capacity and timing remain open.
- [Arrow and suffix measurements](ps1-r7-reference.txt) give 26 and 12
  projected columns to the red right arrows at the two samples. Arrow motion
  was excluded from the packet test. The small trademark and closing
  parenthesis sprites overlap in one rectangle cell. In the dim stock crops,
  five of six threshold tests gave one blank column on the shared row,
  and one had no shared bright row. Their textures and positions are unchanged.
  Check them live before moving either.
- [Repeat builds](ps1-r7-rebuild.txt) reproduce across both discs. The direct
  sector at LBA 1070 uses only copied ranges of LBA 1058 that agree with
  the cached target. The 378 changed bytes including parity exactly match
  the prior direct sector's literal positions. R7 needs no new clean byte
  assumptions. The two [staged copies and synthetic streams](ps1-r7-disc.txt)
  were checked independently on each disc. Two BPS readers agree on generated
  output CRC and SHA-256. The private ZIP SHA-256 is
  `2b3fbf931c5ba85bbaf6b04c25d7a363231ac7c0e285ce9a25946510a6cbad14`.

## Next pass

Use the private Chrono_Cross_PS1_Layout_240p_R7_Both_Discs.zip. No clean
US BIN or runtime was available. R5 assumptions at 934 and 935 still require
the packaged verifier. Keep R4 if it fails. Check both memory configurations,
repeated menu exits, swap and save on hardware or emulator before promotion.
The analog suffix remains a live capture target. For independent work use
the recovered bank and follow Customize (0x801e8c84, helper 0x801e8b50,
indices 83 onward) or Elements. The bank at 0xa0 includes tab-separated
choices and newline-separated instructions. Test actual line breaks and
frame clearances before making changes. Keep 0.999M separate.

## Reproduce

Use Python with assertions, liblz4, NumPy, FFmpeg and Node with sharp. R2
contains the private 480i companion. R4 and R6 are extracted private 240p
packages. VIDEO is ChronoCross_240p_Menu_Comparison_0999e.mp4. Use new
output paths outside the repository. Run the comparison before packaging.

```sh
python ps1_controller.py "$R6" "$OUT"
python ps1_controller.py "$R6" "$REPEAT"
diff -qr "$OUT" "$REPEAT"
python test_ps1_controller_disc.py "$R4" "$R6" "$OUT"
python test_ps1_controller.py "$R2" "$R6" "$OUT"
python ps1_controller_reference.py "$R2" "$R6" "$OUT" "$VIDEO" "$VIEW"
node ps1_controller_sheet.cjs "$VIEW" "$VIEW/Chrono_Cross_R7_Controller.png"
python package_ps1_controller.py "$R6" "$OUT" "$VIEW/Chrono_Cross_R7_Controller.png" "$VIEW"
```
