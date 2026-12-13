# R8 · Native texture and spacing checkpoint

Continue from [R8 dialogs](PS1_CONFIRM.md) at 79a8dbe. Keep the private
R8 two-disc package and R4 fallback. This adds a native ink reader and
checks. No changes to the game, BPS pair, or releases.

## What can now be measured

[Reader](ps1_native_ink.py) verifies R4 and R8 on each US disc. The
graphics archive in cache entry 6108 at +0x26fa8 agrees byte for byte
with both expanded stages 6185 and 6189 in each build. The last record
is the 4-bit usfo TIM at +0x17c20. Its CLUT at (512,176), page at
(512,0), and glyph directory agree across builds. All reads require
resolved patch bytes. Keep the archive and any generated pixels private.

The [host test](test_ps1_native_ink.py) runs the installed converter.
The model takes neutral RGB555 modulation, truncates each channel,
treats palette zero as transparent and draws the foreground over the
underlay. Threshold 1 includes faint support. Threshold 112 is a
brightness comparison on a 0–248 scale. Display filtering, blending,
GPU phase, dither, input timing and real pool capacity remain unknown.

- [52 letters](ps1-ink-alphabet.csv) now have texture evidence. M and m
  keep three lower stems and finish on active row 6 at level 112.
  Lowercase a and s each gain an enclosed region at this level under
  four-connected background counting. Review them on a real display.
  J appears in Items 42 and 63, j in 17, 33 and 44. X occurs in card
  message 50. All three still lack registered on-screen examples.
- [586 indexed lines](ps1-ink-lines.csv) use actual nontransparent
  texels in 11,009 cells. All 10,423 adjacent pairs leave a column.
  Equipment 251 and Items 6 each reach within two columns of the
  right wall. Items 6 has one column at left. At least two rows
  separate successive lines. Source columns describe the R8 inputs
  before conversion. They include earlier spacing changes. X640 uses
  rounded 5/4 scaling and Y240 adds eight to active Y. Ends exclusive.
- [Elements and Customize](ps1-ink-contacts.csv) resolve the previous
  rectangle warnings. Each of 71, 134 and 77 has one clear row over
  shared ink columns. The six cells over the Customize corner have
  zero Q ink in each of four phases even assuming a solid corner.
  The art's extension beyond active row 223 remains a separate issue.
- [Controller](ps1-ink-controller.csv) tests both pages, sprite and
  quad forms and two vertical sample phases. The analog mark's last
  column is transparent. Even the wider ink estimate leaves a column
  before the closing parenthesis. Each title retains its X 64 anchor.
- [Recovery](ps1-ink-recovery.csv) steps layouts 1, 2 and 16 for
  0–99, and the separate three-place caller for 0–999. Lists 47 and
  52 yield identical caption pixels. The two-digit minimum caption
  gap is five columns. The alternate number is tested without that
  caption. At 112, 26 two-digit values touch with no overlap and
  all 26 also touch in the original model. [Four new faint contacts](ps1-ink-digits.csv)
  affect 27, 35, 39 and 92 at threshold 1. The extra column in the
  probe is arithmetic only. Reachability and neighboring stats need
  review before adjusting digit positions.

## Original US video

[Registration](ps1-ink-registered.csv) compares R2 pen masks at
the prior hand-registered anchors to the archived left panel within
±2 units on each axis. All 11 anchors maximize the Dice overlap.
[Separate art checks](ps1-ink-fits.csv) compare six pieces of the dim
analog heading on two pages and the Recovery row showing 10 at four
timestamps. No shift improved those fits. The observed number cannot
identify which caption caller ran.

[Blacksmith](ps1-ink-forge.csv) supersedes the earlier borrowed-letter
estimate. At 112 the first p and following-row k share one column in
the original model, touch in R8, and separate with a one-row lift.
At threshold 1 the lift still leaves contact and halves top clearance.
The [two zero quantities](ps1-ink-quantities.csv) start at X 168 in
three views. Their left edge clears the projected labels by 50 and 41
columns. Blank gaps indicate no shared bright row. The exact caller,
mode, quantity baseline after conversion and nonzero states are still
unverified. No speculative shift.

## Reproduce outside the repository

Use extracted private R2 480i, R4 and R8 240p folders and the 0.999e
comparison MP4. Use Python with NumPy and assertions and Node with sharp.
[Host log](ps1-ink-host.txt) and [private chart registration](ps1_native_reference.py).

```sh
python test_ps1_native_ink.py "$R2" "$R4" "$R8" "$VIDEO" "$OUT"
node ps1_native_sheet.cjs "$OUT/private.json" "$OUT/Chrono_Cross_R8_Native_Ink.png"
```

Next use the reader for Main HP and INNATE, Status and other number
paths. Check a and s across dim states before changing any sampling.
Clean BINs remain unavailable for 934–935. No live 2 MB, 8 MB,
menu-return, disc-swap or hardware tests in this checkpoint.
