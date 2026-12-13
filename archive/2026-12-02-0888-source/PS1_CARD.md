# PS1 Layout R8 · Restore the US memory-card prompts

Private two-disc candidate based on [R7](PS1_R7_LETTERS.md) at 91d3efe.
The archived US panel at 81 and 89 seconds shows uppercase prompts
including DATA. R7 shortened both and used sentence case. [R8](ps1_card.py)
fills the two existing records exactly. Directory offsets, code, Controller
text, glyphs, R5 tracking and R6 margins stay unchanged.

| Record | Start | R7 cell end | R8 cell end | Original ink end | R8 projected ink end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Save 38 | 96 | 283 | 367 | 367 | 367 |
| Load 39 | 96 | 303 | 387 | 387 | 387 |

Ends are exclusive. The card screen uses its own horizontal registration.
The 400-column frame begins at X 88 in both the code and 640-wide archive.
The banners start at Y 278 before conversion, 139 active and 147 on the
centered 240-line model. The [chart](ps1_card_sheet.cjs) uses a registered
grayscale sample from the left panel and estimated R8 ink on a flat ground.
The two added words across these prompts cost four additional cells per
visible banner. [Host tests](test_ps1_card.py) step the dispatch from
0x801ec2d0 through slot selection with a successful status stub and no
buttons pressed. All 16 fixture combinations retain the original pointer
triangle and slot text where present. Two border representations clear
the text. No real card I/O, live capacity or exit behavior was tested.

## Measurements

- [36 comparisons](ps1-r8-items.csv) use the R2 pen on the restored bank
  as the 480i geometry reference. Only 20 have [archive measurements](ps1-r8-ink.csv).
  Blank time means trace only. Repeated slot rows follow Save then Load.
  Ink is measured at 112 within registered regions. The video crop spans
  432 source rows. The final grid projects 224 active rows with eight
  rows above. For Customize and Elements only, map 512 columns to 640.
- [Letter counts](ps1-r8-letters.csv) add E, G, U and Y to R7 coverage.
  Still missing registered J, X, Z, j, q and x. Counts include repeat
  appearances. All 17 M and eight m observations have three distinct
  stroke groups at source row 13 and projected row 6 at threshold 112.
  See [strokes](ps1-r8-strokes.csv) for threshold sensitivity. This
  measures lower stems only. Counters and perceived weight still need
  live review. All 266 comparable same-word pairs have a clear column.
- Customize starts at 0x801ea310 with the window settled. All 15 names
  use native centering, with at most a one-column start change due to
  lowercase t. The measured heading starts one column earlier and ends
  at the same point. Only Arnian Wood has a matched reference. Across
  four decorative phases, the Q in Quill and Papyrus shares six rectangle
  cells with the lower left corner at Y 185. Two frame corners end at 225
  versus the 224-row active boundary, also present at 450 versus 448 in
  the reference geometry. The original art may be transparent there.
  Verify before changing any frame or title.
- Elements starts at 0x801e2364 with the panel registered at (253,336),
  injected state and a stubbed selection. Modes 2 and 7 agree. Records
  71, 134 and 77 show one-row rectangle intersections at the original
  18-row pitch. Independent letter samples from less crowded lines leave
  [one or two clear rows](ps1-r8-tails.csv) under y and p. Counts of
  204 represent sample combinations and thresholds. No line was moved.
  Record 72 is trace only. The longest tested Sort row ends at active
  X 480 or modeled X 600. Check the right margin on a real capture.

## Reproduction and limits

[Build log](ps1-r8-build.txt), [host results](ps1-r8-host.txt) and
[synthetic replay](ps1-r8-disc.txt). Both US disc builds repeat, including
the R7 regression build after factoring the [shared writer](ps1_controller.py).
All 278 differences including parity match the literal positions at LBA
1069. Copied ranges use LBA 1057. The direct, cached and two compressed
copies agree. Two readers agree on generated output hashes. The repeated
private package SHA-256 is
`5b1dec3f3ec49f827e5f0f109194ac4f40919eff3f223e53e83c966b5caf28cd`.
All 16 manifest entries verified. The verifier rejected unrelated inputs.

Use the extracted R2 480i, R4, R6 and R7 240p folders and the original
0.999e comparison video. Use Python with assertions, NumPy, liblz4,
FFmpeg and Node with sharp. Keep all output outside the repository.

```sh
python ps1_card.py "$R7" "$R8"
python ps1_card.py "$R7" "$REPEAT"
diff -qr "$R8" "$REPEAT"
python test_ps1_card_disc.py "$R4" "$R7" "$R8"
python test_ps1_card.py "$R2" "$R6" "$R7" "$R8" "$VIDEO" "$OUT"
node ps1_card_sheet.cjs "$OUT/boards.json" "$OUT/Chrono_Cross_R8_Memory_Card.png"
python package_ps1_card.py "$R6" "$R8" "$OUT/Chrono_Cross_R8_Memory_Card.png" "$OUT"
```

Next use Chrono_Cross_PS1_Layout_240p_R8_Both_Discs.zip. The private clean
BINs remain unavailable. Verify 934 and 935 before use, keep R4 if either
fails. Test both discs on 2 MB and 8 MB, repeated menu returns, slot
switching, save/load on disposable cards and disc change. No release or
1.0 designation. For further host work follow the block prompt at
0x801ecb4c, overwrite prompt at 0x801ed3f0, Profile and remaining letters.
