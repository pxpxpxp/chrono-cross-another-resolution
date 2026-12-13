# R9 · Profile and dim menu lettering

Continue from [R9 party stats](PS1_PARTY_INK.md) at 0583d8d.
Keep the private two-disc R9 package and R8/R4 fallbacks. No binary
change. The [host log](ps1-r9-contrast.txt) uses both pinned US discs,
the older R2 pen, the R9 message bank and R9's installed converter.
All 240p measurements below are host projections.

## New reference checks

- [Kid and Serge](ps1-r9-profiles.csv) add 14 lines and 178 cells at
  157.375 and 37.5 seconds in the stock pane. Each transcribed line
  best matches X 54 and Y 196 + 24 per row in a ±3 by ±2 search at
  brightness 112. The lowest Dice overlap is 0.9091. These are pen
  probes in mode 1. The live string caller remains unknown.
  The tightest right inset against X 215 is 25 columns on Kid's first
  line. The 12-row pitch leaves at least two fully clear rows between
  lines. R5 tracking extends the bright end of Silent Protagonist
  by three columns. No clip or line break change in these probes.
- [59 text groups](ps1-r9-tones.csv) use the traced Controller and
  Customize callers at 74.1, 76.8 and 69 seconds. [699 letters](ps1-r9-samples.csv)
  include 201 dim, 34 over selected bars and 464 full intensity.
  Neighbors within each group leave at least one column including
  faint ink. Video bounds are thresholded within traced cells, with
  cutoffs 67 for dim text, 84 on the blue channel for orange bars and
  112 otherwise. The video score compares the native template at
  its stock anchor. Compression and backgrounds affect it. Nine dim
  L or l samples fall below 0.60 and need cleaner footage.
  Right and bottom are exclusive. The 640 × 240 projection maps
  horizontal coordinates by 1.25 and adds eight to active Y.

## Counters and stems

[52 letters](ps1-r9-contrast.csv) at three neutral gains and six
relative cutoffs give 936 comparisons. Divide gain by 128 and multiply
by the relative cutoff to compare the modeled RGB555 mean. Primary
uses the foreground alone, as in the capacity retry. The test isolates
this layer and does not measure retry frequency. M and m retain three
lower stems on active row 6 in both paths. At relative 96 an underlay
can extend the visible base to row 7. At 112 the main base stays at 6.

At 112, a and s each gain an enclosed dark region at all three gains
under four-connected background counting. Allowing diagonal background
connections also flags g at gains 64 and 128. Recorded dim s has no
enclosed region at the video cutoff in 11 samples. Both the threshold
and the recording can contribute to that difference.

[128 host alternatives](ps1-r9-phase.csv) vary which member of each
nonempty row pair receives full intensity in a or s. No source pixels
change. The test counts dark pockets under both connectivity rules
and checks their upper/lower location, ink fragmentation, vertical span
including fallback, and mean absolute error relative to a two-row
area average. Flipping just pair 3 reduces the four-connected count
error from 16 to 2 for each letter, but fills the top recess across
six columns. Mean error rises from 15.01 to 16.45 for a and 21.84 to
23.88 for s. No trial improves both count errors, matches the pocket
locations at 112, keeps both vertical spans and avoids worse mean
error and fragmentation. Retain R4's sampling. This screen is a host
comparison of alternatives, not a claim about perceived legibility.

## Missing examples

[Stock template search](ps1-r9-search.csv) sampled 708 frames at 4 Hz
on a 512-column grid, adding a 640-column pass at 78–106 seconds for
card text. Known q, x and Z controls scored 0.958, 0.989 and 0.992.
The top J candidate was an Equipment corner, X was in the card slot
text on the wrong grid, and j was on the character model. Keep J, X
and j open. Scores nominate crops only. Short events may be missed.

## Reproduce privately

Use Python with NumPy, SciPy, ffmpeg, Node and sharp. Keep the MP4,
private BPS folders and chart outputs outside the repository.

```sh
python ps1_letter_search.py "$R9" "$VIDEO" "$OUT"
python test_ps1_contrast.py "$R2" "$R9" "$VIDEO" "$OUT"
python ps1_contrast_sheet.py "$R2" "$R9" "$VIDEO" "$OUT"
node ps1_contrast_sheet.cjs "$OUT/private-contrast.json" "$OUT/Chrono_Cross_R9_Profiles.png"
```

Next check the distinct Member exchange screen at 169.875 seconds.
It has a different Status card, HP separator, instructions and current
party panel. Establish its actual grid and route before applying any
in-game menu measurements. Clean sectors 934–935, live 2 MB and 8 MB
returns, hardware and disc changes remain unverified.
