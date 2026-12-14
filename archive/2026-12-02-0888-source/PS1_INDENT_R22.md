# R22 · Key Items indentation

[Parent R21](PS1_CARD_R21.md) · [Builder](ps1_indent22.py) · [Blank advance](ps1_indent22.s) · [Checks](ps1-r22-checks.txt) · [Live ink](ps1-r22-ink.csv) · [Host geometry](ps1-r22-layout.csv)

The R21 reel showed the Einlanzer paragraph one column from the inner left wall. R6 had shifted it four columns left to clear the period. The second exception was a centered Medical Book heading. The original string already contains five leading spaces. A first trial counted these twice and landed at 286. The final version restores the eight-column pen offset throughout Key Items. The native blanks place the heading at 266.

| First visible X in the 512-wide menu | US 480i | R21 | R22 |
|---|---:|---:|---:|
| Einlanzer, all three lines | 246 | 242 | 246 |
| Medical Book heading | 266 | 291 | 266 |
| Medical Book body | 246 | 246 | 246 |

Only the last Einlanzer row needs narrower spaces. The helper checks the saved Items return PC and post-incremented bank index 21 at the blank path. Its five spaces advance three columns each instead of four. The actual gaps between glyph boxes are four columns. The last period ends at X 488 exclusive, leaving three columns before the inner right wall. No words, textures, line breaks or baselines changed. The [host test](test_ps1_indent22.py) traced 586 nonempty rows, including the separate Equipment caller. Only four changed. Neither panel had a text cell intersect a frame or control.

## Live scope

[PCSX-ReARMed tests](test_ps1_live_indent22.py) used the HLE interpreter and PEOPS, 2 MiB and experimental 8 MiB. The Key Items and name fixtures used disposable RAM. R22 was rebuilt twice from the private R21 pair and original US inputs. Both private ZIPs matched. Both output BINs matched the SHA-256 values in the checks.

- Disc 1 used 57 inventory selections including the dummy entry. Of 160 description lines per mode, 140 start at stock X and 20 have the existing one-column correction on initial lowercase t. All 11,553 comparable pairs per mode across inventory and the gear fixture retained at least one blank column on shared rows. Stock list rules still cross some g, y and p descenders. The affected occurrences matched stock. The [continuous return check](capture_ps1_indent22.cpp) alternated the two items on four field trips per mode and compared all eight descriptions with the scrolling captures.
- The 87-frame R21 comparison per mode changed only the two expected panels. The 11 additional snapshots covered Main, Status, Profile, Equipment, Elements, Items, Customize, Controller and card access. All matched R21. The [letter](ps1-r19-letters.csv) and [panel](ps1-r19-panels.csv) results reproduced, including all 3,844 directed letter and digit pairs in Main. The 778 temporary names per mode include 90 M and 74 m samples. Six Status returns and reopen passed per mode.
- Both discs reached both title slots and empty-card messages in both modes. R21 card placement, timing and read traces matched, including early confirmations and two forced preload faults. No physical PS1, MiSTer, populated card, disc swap or Disc 2 gameplay test. These samples do not exhaust story-dependent menus or player data.

## Reproduction

Use an external private work folder. Store extracted R21 patches in base. Use the [R21](PS1_CARD_R21.md) capture setup, retaining R21's trace, bench and still directories. Run the R22 equivalent under vfinal with the same V clock prefix. Use the R19 [name pairs](capture_ps1_pairs19.cpp) and [controls](capture_ps1_controls19.cpp) harnesses under C/pairs/KEY and C/controls for A1 stock, R2 and R8. Run [preflight](capture_ps1_preflight18.cpp) under B for stock and R21, then C for R22. Use the standard 270-step input route in both memory modes. Use compare, items and tight subfolders with no flag, --items and --tight. Run capture_ps1_indent22.cpp under back once per R22 RAM configuration with arguments R2 or R8 and the corresponding absolute Disc 1 CUE path.

```sh
python ps1_indent22.py "$WORK/base" "$BIN1" "$BIN2" "$WORK/build"
python test_ps1_indent22.py "$WORK/base" "$WORK/build" "$OUT"
python test_ps1_live_indent22.py "$WORK" "$STOCK_TRACE" "$PREVIOUS/vfinal" "$OUT"
python chart_ps1_indent22.py "$WORK" "$OUT/compare.png"
python package_ps1_indent22.py "$WORK/build" "$OUT/private.zip"
unzip "$OUT/private.zip" -d "$WORK/check"
python "$WORK/check/verify_r22.py" "$BIN1" "$BIN2"
```

For the [15-scene comparison](PS1_REEL_R21.md), reuse the stock recordings and capture new R22 title and game clips with the R21 recorder and prefix R22. Replace R21 with R22 in a private copy of reel_ps1_21.py for both encode and verify. Both 120-frame Key Items sequences on each side matched the separate description captures in the rectangle X 238–493, progressive Y 173–210 inclusive.
