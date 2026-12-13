# R10 · Elements allocation and quantities

Keep [private R10](PS1_SCROLL.md) unchanged. The allocation caller at
0x801e2364 draws two different labels. Raising both would double the
number of modeled bright header collisions. [Test](test_ps1_allocate.py)
and [log](ps1-r10-allocate-host.txt) use the pinned US R2, R9 and R10
pairs and the archived comparison video.

## Original positions and ink

[24 comparisons](ps1-r10-allocate.csv) cover the right list, quantities,
help, confirmation and sort lines. Nine register against the 480i pane
at 47 s. The R2 template fits best at zero displacement within ±2,
minimum Dice 0.822. Mean threshold 112, raised to 140 over the two
light bars. Blank scores mean trace only. The first quad can be an
offset hyphen. Use the ink bounds for baselines. Ends are exclusive.
Presentation columns multiply active X by 1.25 and add 8 to Y.

Remove All, Remove, Fireball and both quantities retain their X origins.
Tablet starts at 334 instead of 335. Its right edge stays at 394 after
R5 widened the lowercase t advance. Keep that exception. All three
Remove All help lines preserve their breaks and pitch. Auto Allocate
help (73) has one faint shared pixel at (321,181) between lines 1 and 2.
The fourth sort line ends at X 480 with six columns to the modeled wall.

[484 list rows](ps1-r10-lists.csv) cover each selection in Use, scrolled
allocation, manual and automatic allocation. The 11-row fixtures have
12 active rows of pitch. Quantities 0–99 start at 457 in the full lists.
Minimum gaps are two columns within numbers, 50 from name to count,
13 to the assumed wall at 486 and two rows vertically. Manual controls
start at 443, automatic at 287. Only their origins were traced.
[Prefixed IDs 199–201](ps1-r10-prefix.csv) first touch the count with
a synthetic 13-M suffix and three-M actor prefix plus glyph 97.
No evidence the indexed names reach that width.

[All 52 unselected letters](ps1-r10-white.csv) take odd texture rows
under 0x909090 modulation. At mean 112 both M and m retain three stems
on row 6. Only a and s change hole counts. No connected component counts
change. The disabled route uses CLUT 0x2c60. The two modeled sampling
phases are row indices only, pending its palette and raster capture.
J, X and j still need registered native examples.

## Separate allocation paths

[Detail trials](ps1-r10-details.csv) compare the fixed header at Y 172,
labels at 181 and descriptions at 190 and 199. All three state values
produce the same commands. Converter modes 2 and 7 agree. Level and
range use the union of ten digit probes and the earlier inferred sign origin.

* Message 163 at 0x801e2760 can move to 180 in the host trial. It clears
  two faint pixels on the transcribed description and leaves one bright
  row above and below for all seven targets. This allocation combination
  lacks an archived example. Both direct copies would depend on another
  inferred sector, LBA 960. No new patch.
* Message 164 at 0x801e26f8 appends a color at X 401. Single Ally over
  black or blue shares (411,181) at 112 between y and l. Both cases
  also intersect in R2 native geometry. Raising this label turns two
  bright overlaps into four affected cases out of 42. The flags and
  colors are probes. Actual pair availability is unknown.
* [Target sweep](ps1-r10-targets.csv) tests ±7 columns. Single Ally alone
  clears all six colors at −6, −5, −4 or +4. None of the 15 common
  positions keeps a full blank bright row for every target. Preserve
  the shared X at 0x801e28c0.

Run with Python, NumPy, SciPy and ffmpeg using the unpacked patch folders.

```sh
python test_ps1_allocate.py "$R2" "$R9" "$R10" "$VIDEO" "$OUT"
```

Inventory, indexed text, eligibility, levels and controller states are
fixtures. Formatting, string helpers, panel and SDK calls are intercepted.
Next verify which target/color combinations exist in the actual bank,
the 0x2c60 palette and the left assigned-element row. Clean R10 inputs
including 934/935/953, live 2 MB and 8 MB returns and hardware remain open.

The [corrected Use bounds](ps1-r10-tablet-bounds.csv) reserve four empty
fields for the minus sign below 112. The prior CSV omitted these and
shifted the remaining fields. The comparison script now emits the new
filename. The original table stays frozen for exact R10 ZIP reproduction.
