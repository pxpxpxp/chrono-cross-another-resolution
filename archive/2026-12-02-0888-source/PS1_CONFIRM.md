# R8 checkpoint · Card dialogs, Pip and the blacksmith

Use the private [R8 pair](PS1_CARD.md) from aaa5f80. Both US BPS digests,
shared modules and restored graphics match. This checkpoint adds tests
only. Preserve R4 pixel sampling, R5 t spacing and the later fixes.

## What changed in coverage

[Letter counts](ps1-confirm-coverage.csv) now include 49 of 52 letters.
New stock examples are **Z** in Zoah and Zappa, **x** in Experiment and
**q** in equipped. J, X and j still need registered samples. Record 50
has a traced X but the button icon in the footage is not a letter sample.
Counts include repeats and modeled substitutions in crowded rows.

[Per-letter observations](ps1-confirm-shapes.csv) cover 136 letters in
[11 transcribed rows](ps1-confirm-registered.csv). Rows 0–6 are Pip's
Profile in reading order, 7–8 the roster names, 9–10 the two forge counts.
These use hand-registered starts and the actual pen and converter with
assumed modes 1, 0 and 4. Caller, colors and runtime placement are open.
For 640×240, scale the 512 horizontal units by 1.25 and add eight to
active Y. Right and bottom coordinates are exclusive.

- Pip keeps X 54 and a 12-row active pitch. Origin and Dominant Paw end
  at 213 against the observed border at 215. Their projected ink ends
  at 212 and 213. R5 adds one column to four Profile rows.
- Both M and both m in these rows retain three lower stems at level 112.
  The [card trace](test_ps1_confirm.py) adds 19 M observations with the
  same result. Four-connected background regions at 112 increased in
  eight lowercase a samples and one s. The a can look like an 8 if the
  upper opening closes. Test the actual texture and display before any
  glyph edit. No letter lost a closed region at 112 in these 11 rows.
- [Forge gaps](ps1-confirm-tails.csv) compare pre-t tracking and R8 on
  the same converter. At levels 88 and 100, the first p in equipped and
  the k beneath go from one column of overlap to touching. At 112 they
  have one clear column. A one-active-row lift of the upper text clears
  the low-level contact, but reduces top clearance. No change applied.
  Blank means no shared lit row. The q retains its counter at all three
  shape cutoffs. To separate shared rows, the projection uses isolated
  Profile p, t and k, removes the t from the q tail and masks the tops
  of two lower cells. See [registration code](test_ps1_profile_rows.py).
  Trace the real forge caller and adjacent quantities before adjusting.

## Memory-card dispatch

[124 line entries](ps1-confirm-dialogs.csv) cover messages 41–70 and
132–133 in 50 fixture combinations. The 480i reference uses the R2 pen
on the restored bank. Two frame packet representations clear all tested
text. Records 132 and 133 gain seven and two columns with t tracking.
The longer ends at 462 with 83 columns to the frame. The host now steps
the two-bit save flag reader with synthetic fields, including SRAV and
BGTZ. For nonzero flags and selector 2 the branch at 0x801eb934 skips
ordinary details. Both bits set select 133.

[19 stock lines](ps1-confirm-measured.csv) use the left panel at 84.8,
87, 93, 94.75, 99 and 99.5 seconds. The card uses the full 640 horizontal
units. Map the 480 displayed lines to 432 registered rows, halve Y and
add eight for presentation. At threshold 112 all top positions agree.
Three P starts move one ink column inward. The slot 2 error's final
exclamation ends one earlier. Cell anchors stay fixed. The 276 comparable
projected neighbors leave at least one clear column at 88.

Overwrite and format retain a 42-column minimum gap from the message
to the choice frame. The triangle tip is X 431 and the text starts at
432. All 32 host choice cases passed, including wrapping and selecting
NO. Dispatch begins at 0x801ec2d0 with synthetic input, status and slot
data. External services, sound, file details and navigation are stubbed.
These transitions end at the dialog boundary. They do not verify I/O,
capacity, timing, a safe menu return or a real save.

## Reproduce privately

Use the same extracted directories and verified comparison video as
[R8](PS1_CARD.md). Never commit the JSON strips or chart. See the
[host log](ps1-confirm-host.txt).

```sh
python test_ps1_confirm.py "$R2" "$R6" "$R7" "$R8" "$VIDEO" "$OUT"
python test_ps1_profile_rows.py "$R2" "$R6" "$R7" "$R8" "$VIDEO" "$OUT"
node ps1_confirm_sheet.cjs "$OUT/strips.json" "$OUT/Chrono_Cross_R8_Letter_Comparison.png"
```

Next prioritize live samples of a, s, J, X, j, the forge and Profile.
The clean BINs remain unavailable for sectors 934–935. Keep R4 as fallback.
Both discs still require live 2 MB and 8 MB returns and hardware validation.
No new build or release.
