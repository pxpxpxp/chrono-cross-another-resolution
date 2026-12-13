# PS1 Layout R2

R2 is a private two-disc experiment based on [PS1 Layout R1](PS1_LAYOUT.md).
The R1 files remain reproducible from commit cf8cc902. Use a fresh directory for
each R2 variant. Type 128 remains a separate typography branch.

## What changed

- **480i** keeps the 512 × 448 native in-game drawing path. The exit at
  0x801d3f34 now goes from the existing GPU drain and blanking sequence
  directly to 0x8003ccb0. This avoids entering the 240p buffer cleanup
  wrapper on a path that never installed the compact renderer. The two
  memory paths still have their own dispatch logic.
- **240p** retains 512 × 224 active samples. For eligible opaque, neutral
  FT4 commands and converted sprites, the first quad uses the native UVs
  with 78/128 modulation. The second uses full intensity and V+1. The aim
  is to let the first draw show through transparent pixels of the second.
  Both draw at the same X, Y and width. The filter checks palette/page
  pairs, texture extents, corner agreement and vertical scale. It excludes
  tinted, blended, warped and texture-boundary cases. Ineligible commands
  keep one sample. The game retains its original glyph textures.
- If the extra draws fill the 64 KiB bank, the converter starts the list
  over once with single sampling. If that also fails, the existing null
  result remains. The node and pointer limits are unchanged. Dense frames
  can incur extra work or switch appearance.
- The line parser no longer subtracts a stale register from command size.
  R1 could read beyond the synthetic input after a preceding page command.
  Axis-aligned flat and textured dividers one source row high now keep
  positive height when both vertices otherwise round to the same row.

## Reference trials

[The calibration](ps1_trials.py) scores 128 unique combinations for each
of nine groups, 1,152 comparisons in total. It uses two choices of dominant
source row and 64 underlay gains from 64 through 127. The first view of
each menu sets the parameters. A second timestamp or view checks the choice.
Some controls share a scene or save. Source images are the two stock WebPs
and original US panels of the private 0.999e comparison video. The repository
stores only [scores](ps1-r2-scores.json) and [trials](ps1-r2-trials.csv).

Inside selected text boxes the model estimates bright neutral ink and
compares it with the source row pair. Loss combines absolute tone error,
thin-stroke loss, weight error and horizontal edge error. Lower is better.
The shared choice minimizes mean plus worst relative loss above each
menu's best result. It uses the odd row as the dominant sample and gain
78. Check-view scores below compare odd only, even only and both samples.

| Menu | Odd only | Even only | R2 model |
| --- | ---: | ---: | ---: |
| Main | 0.483 | 0.419 | 0.212 |
| Status | 0.423 | 0.361 | 0.186 |
| Equipment | 0.408 | 0.392 | 0.227 |
| Items | 0.294 | 0.265 | 0.174 |
| Elements | 0.328 | 0.378 | 0.233 |
| Profile | 0.525 | 0.488 | 0.253 |
| Controller | 0.325 | 0.307 | 0.201 |
| Customize | 0.311 | 0.289 | 0.176 |
| Memory card | 0.330 | 0.328 | 0.203 |

The scores describe a pixel model. The sheet and video preserve the archived
640-wide presentation and approximate text coverage in selected boxes.
They cannot reproduce the original CLUT transparency, raster phase, occlusion,
timing or exact packet eligibility. Each 240p preview is a projection.
No version was run 128 times in an emulator.

## Checkpoints

- [BPS rebuild](ps1-r2-rebuild.txt) and [replay](ps1-r2-tests.txt) cover
  both US discs. The host test steps setup and exit with external SDK calls
  stubbed and compares direct, staged and cached copies.
- [Glyph checks](ps1-r2-samples.txt) exercise the installed shared code on
  synthetic streams across overlay modes. A–Z and a–z run for every group.
  These are separate from the reference trials.
- [Indexed text](ps1-r2-text.txt) tests 11,009 native-sized Equipment
  and Items commands. The underlay was emitted on 10,650. The test also
  exercises 330 synthetic inventory glyphs and compares the Type 128 limit.

## Reproduce privately

Use the pinned Lighter Pixel Font BPS pair, Python 3 with assertions,
system liblz4 and the extracted private Type 128 BPS directory.
The reference work uses NumPy, FFmpeg, Node.js and sharp.

```sh
python build_ps1_layout.py "$LIGHTER1" "$LIGHTER2" r2
python test_ps1_layout.py "$LIGHTER1" "$LIGHTER2" r2
python test_ps1_text.py "$LIGHTER1" "$LIGHTER2" r2 "$TYPE128"
python test_ps1_samples.py "$LIGHTER1" "$LIGHTER2" r2
python ps1_trials.py "$PRIVATE/ChronoCross_240p_Menu_Comparison_0999e.mp4" "$PRIVATE/views"
node ps1_sheets.cjs "$PRIVATE/views"
node ps1_reel.cjs "$PRIVATE/views" "$PRIVATE/r2.mp4"
```

Clean BIN application, live emulator and hardware runs are outstanding.
Capture the native signal and match the same saves on both discs at
2 MB and 8 MB. Check compact strokes, M and m, descenders, HP, INNATE,
the Recovery value 10, headings, controller captions and memory-card prompts.
Watch for overdraw, missed rows, dense inventory slowdowns, menu exit,
repeat entry and disc swap. Use a disposable memory card.
