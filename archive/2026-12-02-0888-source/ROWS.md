# Type 121 · Controller and Equipment

December 12, 2026. Private two-disc candidate built directly from the pinned December 2 .888 Lighter Pixel Font BPS pair. Type 121 retains the [Type 112](OPTICAL.md) glyphs, advances, Main party edits and isolated-digit guard. It changes two placement paths. No game image, public release or freeze diagnostic is included.

## Why the wider test matters

The old CPU stepper could begin after the game had already selected a font, scale and origin. The [caller harness](menu_caller.py) begins at 0x801909c8 for synthetic menu draws. It executes the fit loop, calls through the 0x801d1930 overlay entry, runs the mode filters, checks admission and reads the emitted packet rectangles. The separate card timer test starts at 0x80193894. Both US patches contain the same 4 KiB dispatch header at LBA 937 and in the prefixes of entries 6184 and 6188 within each disc.

The harness uses a mock draw context and aligned text. It models load and branch delays. It does not identify every upstream packet, execute the game loop or reproduce the video system. Label and field coordinates below are inclusive renderer pixels. Treat them as conditional on the tested routes.

## Controller labels

The mode 5 override recognizes the exact lowercase word “button”, X 414–420, Y 159 or 183 and a controller state of 2 or 3. It issues two draws. The five-row START or SELECT label previously began six rows below the seven-row word. Its last ink ended four rows too low. Changing the offset to two and moving each label one column toward a common right edge gives these measured results.

| Caption | Type 112 label X | Type 121 label X | Old gap | New gap | New bottom row |
| --- | --- | --- | ---: | ---: | ---: |
| START | 385–423 | 386–424 | 6 | 5 | 165 |
| SELECT | 383–425 | 382–424 | 4 | 5 | 189 |

The second word still spans X 430–464. All 56 trigger combinations and 18 nearby controls passed on each disc. Outside the matching path, other uses of “button” keep the original positions.

## Equipment digits

The mode 3 guard recognizes single digits in X 176–199 at Y 60 and 84. It forces a scale of 10/8 and an extra two columns of offset for 1. Type 112 uses slot origins 186, 194, 201. The last two seven-column digits can meet. On the M.DEF. row only, the [new selector](row_fit.py) uses 185, 193, 201. The right edge stays at 207 even for a final 1. The recovery row retains 186, 194, 201.

The selector occupies five previously unused descriptor-run slots 573–577, after 571 used slots and immediately before the Type 112 prefix. The shared instruction at 0x8018baec is another routine's entry and remains intact. The builder checks every descriptor and recomputes the main and helper checksums and staged copies. Confirm instruction cache behavior in both memory modes before release.

Each disc passed 1,440 M.DEF. traces and 1,440 unchanged recovery controls. Building 0 through 999 from the traced cells reduced values without a blank column from 891 to zero. This counts a synthetic domain, not observed occurrences. A narrow 1 has more whitespace. The modeled 21 matches the archived Menu Text Test ink with the calibration described below.

## Archived screen checks

[Field matching](trace_fields.py) checks both original ZIP hashes and the source Disc 1 BPS. It reconstructs the archived 512 × 224 presentation grid and compares complete white-pixel sets. One consistent translation of X −1 and Y +2 fits the ten tested fields. The assumed starting positions, menu flags and cell budgets are fixtures, not live RAM observations. They are one solution to the archived masks.

- Main's timer uses seven digit calls and two period draws for each colon. All 200 ink pixels match. The Main and memory-card time tables reserve eight columns for ordinary digits, with separate punctuation and 1 adjustments.
- Currency including G matches 73 ink pixels. The two star counts and slash match 124. All six party HP masks match. See [field counts](type121-fields.txt).
- With the existing layout-0 shifts and the isolated-digit cap, projected gaps before the slash, after the slash and before INNATE are 5/4/9 for 243, 3/4/7 for 214 and 3/4/7 for 204. The archived figures were 5/3/6, 4/3/5 and 4/3/5. The remaining asymmetry changes direction with the digits. Moving the slash globally would make at least one card worse.
- The standalone digit caller chooses 11/8 for most digits with an eight-column budget. The Type 112 guard leaves seven columns of ink. Widths of 7, 9 and 10 produce 10/8, 12/8 and 13/8 in those tests. It remains possible for a single HP digit to be affected. The memory-card prompt still starts at X 149 and ends at X 300 on the tested inputs.

## Reproduce

Use Python 3.11+ and system liblz4. Pillow is needed for the ZIP comparison. DISC1 and DISC2 are the December 2 Lighter Pixel Font patches in US disc order. INPUTS contains the two original ZIPs and the extracted Lighter Pixel Font folder named after its ZIP.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test121 --rows
python3 test_menu_type.py "$DISC1" "$DISC2" test121 --rows
python3 trace_fields.py "$INPUTS"
python3 row_proof.py "$DISC1" rows121.svg
```

[Both-disc test log](type121-tests.txt). The full synthetic BPS replay checks changed sectors and CRC differences using the two inferred source sectors documented previously. Fresh clean-disc, emulator and hardware tests remain pending. At 640 × 240 confirm the two Controller lines and nearby controls, actual M.DEF. and STAMINA RECOVERY draws, HP and INNATE, the timer and long descriptions. Test 2 MB and 8 MB, repeated menu return, field re-entry and disc swap. The separate Status placement prototype and Equipment rule relocation remain outside this patch.
