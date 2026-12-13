# R18 hardware test candidate

[Build notes](PS1_GEAR_R18.md) · [Checks](ps1-r18-preflight.txt) · [Cold boot timing](ps1-r18-clock.csv) · [Name samples](ps1-r18-names.csv) · [Scrolling inventory](ps1-r18-inventory.csv)

No patch changes. Both standalone BPS files from the private ZIP replayed against the clean US BINs. Rechecked the manifest, sectors 934, 935 and 953, full output CRC and SHA-256. The R17 fallback remains independent.

## Cold start and Continue

US Disc 1, PCSX-ReARMed HLE interpreter with PEOPS, one process per cold boot. A frame here is a retro_run step at nominal 60 Hz. The title interval starts with the Start press that skips the intro. The card interval starts with X on Continue and ends at the first legible two-slot prompt, before any save is selected. These are emulator timings.

| Build | Start to choices | Continue to slots at 2 MiB | Continue to slots at experimental 8 MiB |
|---|---:|---:|---:|
| Clean US | 278 | 66 | 66 |
| R15, R16, R17 and R18, each | 290 | 68 | 226 |

For this schedule, Down starts at frame 1784, X at 1845. Stock's title read of 163 sectors starts at 1522 and ends at 1604. The relocated R18 range 10370–10532 starts at 1535 and ends at 1617. The preceding read ends at 1511 versus 1515, followed by a gap of 11 versus 20 steps. The final title read itself takes the same time. The altered disc layout and read schedule account for the later presentation in the trace. Exact physical seek time is unknown.

The additional 8 MiB wait varies with input timing. Entry 6108 spans 923 sectors starting at LBA 5113, verified against the R18 directory and cache signature. The expanded run requests that block from frames 1632–2000. The first card-screen resource request follows at frame 2011 and the selector appears at 2071. The 2 MiB run skips that block and begins its card reads at 1853. An unmodified game on the expanded emulator also skips the block. The delay predates R18.

| R18 expanded, frame of X | Frames to selector | Frame of selector |
|---|---:|---:|
| 1685 | 386 | 2071 |
| 1710 | 361 | 2071 |
| 1845 | 226 | 2071 |
| 1945 | 126 | 2071 |
| 2085 | 68 | 2153 |

Waiting at the title lets the cache fill but does not eliminate the work. A four-step Down press beginning when the slots appeared moved the cursor within two steps. A press beginning six steps earlier was missed on the common schedule. No claim about the exact earliest input boundary. A future speed experiment should preserve cache integrity across menu returns and check both memory configurations before replacing R18.

## Menu checks

- The 2 MiB Disc 1 replay compared 11 views with 15 GPU samples each. The 912 matched character origins retain the expected halved vertical coordinates. The variable third member is excluded. The only R17 image difference in those views was 816 pixels inside the four Equipment heading areas. Main, Status, Equipment and Elements retain six and seven clear columns at Serge's HP slash and nine before INNATE.
- Additional stock, 2 MiB and expanded boots covered Profile, equipped gear, armor and accessories, Elements Use and Allocate, both Remove descriptions, Key Items, Customize and both Controller pages. The retained expanded Profile frame had no new text commands. Its text region was checked against 2 MiB by image. Both discs reached title and empty-card selection in both memory configurations. Six continuous Status visits, field returns and reopen passed per RAM configuration on Disc 1. The four transition windows retain 0, 1, 2 and 4 fully black frames for Status, Equipment, Use and Allocate.
- All 62 alphanumeric keys stayed lit across 15 name-entry frames per RAM configuration. Separate temporary party names covered A–Z, a–z and digits including J, X and j. All 4,227 opaque texels across 96 positions matched the predicted menu pixels per R18 configuration. M and m retain three lower strokes. All 80 adjacent pairs have a clear column on shared rows. R5's t advance remains visible in the six-t stress case.
- A temporary inventory scrolled 57 selections including diagnostic 64. Unused entries 54–60 were omitted. These and accessory 251 yielded 12,615 character draws per configuration, including repeated list rows. All 11,553 comparable pairs in the scrolling list and descriptions cleared. Rules overpainted the same 389 descender occurrences in the original and R18. Einlanzer and Pendragon Sigil A retain two columns to the right wall. The Medical Book title keeps its intentional inset. Separately, all 183 sampled gear IDs matched expected bright baselines in both Status and Equipment in 2 MiB.
- Host replay of both patches covered 405 Equipment and 181 Items lines, 10,423 adjacent pairs and the alternate recovery number routes. Check lowercase a and s on the display, since one brightness threshold closes an extra counter. The faint edges on 27, 35, 39 and 92 can touch in the recovery model. No new bright contact was found at level 112. The analog suffix had one clear column in the host model.

These are sampled menus and disposable fixtures. They do not establish normal inventory eligibility, every story or party state, occupied cards, saves, swaps, Disc 2 gameplay, MiSTer or physical PS1 behavior. No memory card writes.

## Reproduction

Use the [private trace setup](PS1_FONT_TRACE.md) and [R16 replay routes](PS1_NATIVE.md). Compile the new C++ harnesses in the same manner. Place the extracted ZIP in WORK/build. Use fresh folders. Run the R16 title, game, transition and continuous return tests under WORK/run with R18. Supply the stock title and game traces, R17 game traces, R15 transition control and the original R14 study's clean A1 stills separately.

Build capture_ps1_preflight18.cpp for 2 and 8 MiB. In each of WORK/compare, WORK/items and WORK/tight invoke it three times with A1 plus the original CUE, R2 plus R18 and R8 plus R18. Only R8 uses the expanded core. Add no option in compare, --items in items and --tight in tight. In WORK/gears use capture_ps1_rails.cpp with B and the R18 Disc 1 CUE. B denotes the harness route here. A1, R2 and R8 in the CSV denote stock and the two R18 memory configurations.

For timing, run prepare_ps1_clock18.py in separate disposable emulator source trees before rebuilding. Compile capture_ps1_clock18.cpp for each memory model. The timing CSV specifies the two arguments following the CUE path, down_after_start and down_after_x. Use A1, F1, H1, J1 and L1 for stock through R18 in that order. Capture stdout and stderr as PREFIX-MiB-DELAY-MOVE.times and .reads. The image detector uses the previous speed comparison's regions, green above 38/63 and at least 65% overlap by intersection over union. Require the 95% match and first cursor to agree. A second cursor delay of -1 means the tap did not select the second slot.

```sh
python3 "$SRC/test_ps1_banks18.py" "$WORK/build" "$HOST_REPORTS"
python3 "$SRC/test_ps1_preflight18.py" "$WORK" "$STOCK_TRACE" "$R17_TRACE" "$CONTROL" "$STOCK_STILLS" "$REPORTS"
python3 "$SRC/test_ps1_clock18.py" "$CLOCK" "$R18_DISC1_BIN" "$REPORTS/ps1-r18-clock.csv"
```
