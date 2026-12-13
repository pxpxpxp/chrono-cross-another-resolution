# R9 · Member roster and Tele-Porter

Continue from [Profile and contrast](PS1_CONTRAST.md) at eaf89e9.
Keep the [R9 party build](PS1_PARTY_INK.md) and prior fallbacks. No patch
changes. The [host run](ps1-r9-member.txt) checked pinned R2 and R9 on
both US discs and compared the shared overlay and texture inputs before
running the common code. R4 sampling and R5 t spacing remain in place.

## Member's Condition

[Trace](test_ps1_roster.py) starts inside the roster loops at 0x801d9820
and 0x801ddef0. It supplies the caller anchors, character records, visibility,
names, HP and SDK responses. The formatter checks the actual %3d string.
The pen and indexed digit draws run on the host. Frame conversion uses
mode 0 and checks sprite and FT4 routes. Screen state and order of drawing
overlapping layers need live confirmation.

- [135 components](ps1-r9-roster.csv) cover names, HP, current, slash and
  max. The original 480i pane at 175.5 seconds has 16 occupied rows out of
  17. All 80 R2 templates match best at their traced origins within ±2
  pixels at threshold 112. Minimum Dice overlap is 0.8571. The 12-slot
  loop uses the same fixture truncated to 11 occupied rows. Its 55 scores
  are blank because no matching recording was identified.
- Lists 141 and 143 start at (8,32) and (8,167). Name origins start at
  (24,40) and (24,175) with pitch 20. HP and number origins use Y + 2.
  HP starts at X 124, current at 152, slash at 190 and maximum at 200.
  The table gives exclusive ink limits in source coordinates, projected
  512 × 224 and a centered 640 × 240 presentation (X × 1.25, Y + 8).
- [Row gaps](ps1-r9-roster-gaps.csv) include faint ink. Minimum clear
  columns are 1 between letters, 52 before HP, 6 before current, 5 and
  6 around the slash and 3 to the panel. Marcy above Korcha touches
  faintly in both layouts. Zappa above Orcha loses one blank row at
  threshold 1. Both retain a clear row at 112.
- [58 synthetic rows](ps1-r9-roster-stress.csv) cover alternate Lynx,
  one to three digits and six-letter probes. M and m keep three stems
  on row 6. Ten adjacent pairs touch at 112 without overlapping. J, X
  and j still need native screen samples.

## Last-slot risk

[272 probes](ps1-r9-bottom.csv) put each of 16 names and 52 single
letters in the last slot on both routes at levels 1 and 112. The recorded
Radius projects flush with the border. Other placements are synthetic.
A hit counts a shared lit coordinate, independent of which layer wins.

| At 112 | R2 geometry | R9 projection | Affected projected letters |
| --- | ---: | ---: | --- |
| 17 slots | 5 names | 5 names | g j p q y |
| 12 slots | 5 names | 3 names | g y |

Serge, Marcy and Razzly intersect the lower rule in both projections.
Viper and Zappa also intersect on the long panel and at level 1 on the
short panel. The long panel adds a faint Q contact with two shared pixels.

[72 border trials](ps1-r9-extensions.csv) vary the bottom pieces by
0–8 source rows across two sampling phases, two levels and both panels.
The 17-slot rule occupies active rows [188,190). The first mapped button
can start at 193 across the eight mappings tested. Moving the rule down
four source rows leaves letters touching. Five gives a clear row each
side but thins the rule and offsets its corners. Six keeps both strokes
but leaves no clear row to the button. The 12-slot rule at [206,207)
can move four source rows with a clear row above. Its lower controls
remain unverified. Do not move either panel yet.

## Tele-Porter

The video labels the original scene 240p. [Five frame pairs](ps1-r9-exchange.csv)
compare stock with historical 0.999e at 166, 168, 169.45, 169.875 and
171 seconds. Prompt 0 selects from the party and 1 selects a replacement.
The recording has 216 distinct vertical bands across 480 displayed rows.
X uses the archive's 640 columns. Centered Y adds 12 for illustration.
These coordinates do not establish native framebuffer width.

All 115 masks match best at zero displacement within ±2 X and ±1 Y.
Minimum Dice is 0.9667. Only Serge's STR value at 166 differs in bright
bounds by one column. [130 gaps](ps1-r9-exchange-gaps.csv) separate box
limits from same-scanline ink. Stock HP slash ink gaps are 8/5 for
Serge, 4/7 for Kid and 7/7 for Norris. A fixed shift would work against
at least one case. Keep the original anchors.

This card has two stat columns and three lines. In the R9 menu directory
only lists 7, 47 and 52 among 182 populated lists carry the specific
M.RES. sprite at (+113,+63). Those cards have three columns. The exchange
caller is unresolved. No live R9 footage was measured.

## Reproduce privately

Use Python, NumPy, SciPy and ffmpeg. Supply the unpacked patch directories
and ChronoCross_240p_Menu_Comparison_0999e.mp4. Keep inputs outside Git.

```sh
python test_ps1_roster.py "$R2" "$R9" "$VIDEO" "$OUT"
python test_ps1_exchange.py "$R9" "$VIDEO" "$OUT"
```

[The second check](test_ps1_exchange.py) optionally accepts both clean BIN
paths in disc order after the output folder. Both R9 streams copy bytes
16–2351 from LBA 1069 into 1081. A future border edit would depend on
the staged reconstruction of 1069. The optional path checks clean SHA-256
and sectors 934, 935 and 1069 read-only. No clean media supplied this run.

Next establish which last-slot names are reachable, check the short
panel's lower controls and capture both bottom rows with descending letters.
Live 2 MB and 8 MB returns, disc changes and hardware remain open.
