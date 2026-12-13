# R13 · Status descenders and party bars

Private US test pair based on [R12 live](PS1_LIVE.md). [Checks and hashes](ps1-r13-checks.txt) · [Capture IDs](ps1-r12-views.csv) · [Frame checks](test_ps1_live_bars.py)

## Mythril

In Kid's Status view the R12 underline passed through the bright tail of y and both g tails. The original also intersects the descenders, but at 480 lines the hook continues past the rule. The short R12 hook finished directly on the rule. The two-row lift in R13 is an intentional 240p readability exception matching Equipment. The lowercase y starts two rows below the top of M and descends two below its baseline, exactly half the original four-row offsets. No global change to y or to the line spacing.

Measured bright ink in capture 09, inclusive native rows, minimum RGB channel above 145. The underline is measured separately. On R13 the dim edge can occupy the row before the rule.

| Version | Dagger M | Dagger y and g | Rule start | Mail y | Rule start |
|---|---|---|---|---|---|
| PS1 US 480i | 217–230 | 221–234 | 232 | 269–282 | 280 |
| R12 240p | 108–114 | 110–116 | 116 | 134–140 | 140 |
| R13 240p | 106–112 | 108–114 | 116 | 132–138 | 140 |

The bright M spans X82–90 and y X94–99 in each version. R5's intentional extra column before t stays. Both Mythril lines are stable for the last 144 frames of capture 09 and all 160 frames of Equipment capture 19. Weapon and armor masks in Status match Equipment at four thresholds for Serge, Kid, Fargo, Leena and Doc. The five-slot test includes populated accessories on the host. Live coverage of these names is limited to weapon and armor.

[The builder](ps1_bars.py) changes the three caller offsets from 16 to 12 in 480-line coordinates. This lifts the Status weapon, armor and three accessory origins by two output rows. It replaces the older position-based Equipment adjustment at the caller, preserving Equipment's existing placement. The font and installed graphics are identical to R12.

## Green bars above INNATE

The even-Y, 5 by 3 sprite collapsed to one row sampling a dark texel. [The sampler](ps1_bars.s) selects its green middle row only for that packet signature. The odd-Y Elements route already works. The original has thin horizontal separators. A 240-line display combines each original row pair, so consecutive green rows appear solid.

- Compared 75 matched final frames from three separate boots. 42 R13 frames were pixel-identical to R12. Animation phase, clocks and cursors can vary.
- 31 empty regions in R12 regained their marks, including three on the Elements entry view omitted from the first R12 probe. Three Elements recovery controls stayed intact. All 34 R13 masks match the union of each 480i row pair.
- 2,284 region checks over 1,644 frames from ten R13 clips retained all 39 lit pixels per full grid. The smaller Arni grids were checked on final frames only.

## Reproduction and limits

From this directory use the extracted R12 pair, both original US BINs and a fresh output folder. Verification uses Python 3 and the existing project dependencies. The optional frame check uses NumPy and the private uncompressed recordings. A, B and C are original, R12 and R13. Use two-digit capture IDs, e.g. C09end.ppm (RGB P6) and C09.rgb (little-endian RGB565).

```sh
python3 ps1_bars.py R12 us1.bin us2.bin R13
python3 test_ps1_bars.py R12 R13 us1.bin us2.bin
python3 package_ps1_bars.py R13 Chrono_Cross_PS1_Layout_240p_R13_Both_Discs.zip
python3 test_ps1_live_bars.py snap vid
```

Both standalone patches and ZIP rebuilt byte-identically. Both clean inputs matched including LBAs 934, 935 and 953. Two readers agreed on both target hashes. Each disc changed 94 sealed sectors relative to R12. The host also checked 5,832 sampler cases and 11,009 unchanged indexed drawing commands. Host instruction counts do not measure loading speed.

PCSX-ReARMed, same 2 MiB interpreter and software GPU as the R12 run. Disc 1 passed six consecutive field → menu → Kid → Status gear → field cycles and a final reopen. From a field state made with R13, tap Triangle, wait 181 frames, Cross 38, Right 21, Cross 112, Cross 43, Circle 104, Circle 163. Taps last four frames. Repeat without reloading state, then Triangle 182. Disc 2 reached Continue and save details only. No disc swap, Disc 2 gameplay, 8 MiB, MiSTer, physical PS1 or load timing result. Menu rasters are 512 columns or 640 on card screens. The comparison is a 4:3 presentation with nearest-neighbor details. No public release change.
