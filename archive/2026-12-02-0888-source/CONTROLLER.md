# Type 124 · Controller and Customize

December 12, 2026. This private test pair carries [Type 123](EQUIPPED.md) forward from the pinned December 2 .888 Lighter Pixel Font BPS pair. It retains all glyphs, including M, and the earlier Equipment clearance, HP, INNATE, caption and stat work.

## Which path draws the label?

The 40-column sprite probe in [Type 122](SECTIONS.md) missed a separate path. Starting the [trace](controller_route.py) at 0x8018a498 in mode 5 reaches 0x8018a5fc, which calls the setup at 0x8018e228. The mode check at 0x8019035c skips the earlier sprite helper. The main loop matches the individual primitives at 0x8018aa28, calls the table wrapper through 0x80194000 and 0x8018cd30, and reaches 0x80190414. The host supplies mock primitives from graphics descriptors, a panel origin, a controller state and a synthetic stock width table. It stubs packet preparation at 0x8018cdd4. This establishes the behavior of that route with those inputs. Which route appears in a particular live frame remains unverified.

The width table at 0x80072580 controls how much space the helper allows for each string. Near the fit threshold it can pull the left edge away from the requested position. Larger budgets can already look correct. Type 124 gives three exact string pointers fixed drawing widths after input validation on the mode 5 path with a non-null context. It preserves the original table-derived cursor increment and the supplied coordinates. A different call using the same mode and pointer would also receive that width.

| Label | Pointer | Width | Ink X with panel X 32 | Example Type 123 left edge |
| --- | --- | ---: | --- | --- |
| Controller | 0x8018dd3b | 58 | 42–96 | 37 at advance 5 |
| Customize | 0x8018dca5 | 60 | 42–99 | 38 at advance 6 |
| Analog Controller prefix through K | 0x8018dd46 | 175 | 42–215 | 36 at advance 6 |

The [in-place edit](controller_fit.py) changes only the selector in the font helper at 0x80190790–0x801907e7, 0x8019084c–0x80190853 and 0x8019087c–0x8019088b. The main fingerprint, checksums and compressed copies follow the edit. No new memory allocation or graphics change.

## Host results

- [Two builds](type124-tests.txt) reproduced both US patches byte for byte. Generated-source replay against Lighter checked 142 changed sectors per disc, CRC differences, sector protection, direct, cached and staged copies and 4,352 stat traces per disc. Four source sectors still depend on the previous reconstruction. Relative to Type 123, 28 sectors changed per disc.
- [Route tests](type124-route.txt) read both outputs back, compare the shared modules and run the same code once on the identical data. The selector matched 864 target cases and left the compared fit arguments unchanged in 20,256 controls. At 528 paired draws the three strings retained at least one blank column between neighboring glyphs and reached 8/8. Tests include sprite and quad geometry, two packet formats, two layouts, both preparation outcomes and integer advances 1–11.
- The nonuniform sweep builds one synthetic table for each achievable width using advances 4–8. Across 37 Customize, 41 Controller and 113 analog budgets, each Type 124 string produced one invariant mask. Type 123 declined 32 of those 191 inputs. Both 6/8 and 7/8 output appeared in the earlier analog tests. None of these figures count observed live defects.
- The 144 neighboring cases and all 30 Customize frame-choice controls were unchanged. At X 84 Y 304 the second Controller piece is consumed without redrawing it. Moving it one row in either direction produces a fallback quad. The two empty records at 0x50d0 and 0x5088 are consumed. The closing parenthesis at 0x507c draws separately.
- Twenty paired fallback tests follow output through the packet link. For panel origin (32,306), the symbol at 0x50c4 occupies the rectangle X 227–238, Y 150–152 using half-open raster bounds. One parenthesis pixel at (238,150) lies inside it. The source texture is unavailable, so visible overlap is unknown. No symbol or suffix moved. Check the symbol and right edge together before adjusting either.

## Reproduction

Use regular Python 3.11+, Pillow and liblz4. INPUTS contains the original Lighter Pixel Font ZIP extracted to a directory named for its stem and the private Type 123 ZIP. DISC1 and DISC2 point to the original Lighter Pixel Font BPS files. Use empty destination paths.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test124 --controller
python3 build_menu_type.py "$DISC1" "$DISC2" repeat124 --controller
diff -r test124 repeat124
python3 test_menu_type.py "$DISC1" "$DISC2" test124 --controller
python3 test_controller.py "$INPUTS" test124
python3 controller_proof.py "$INPUTS" test124 controller.svg
```

The plot uses separate title and analog samples with synthetic origins. It marks the symbol interval without inventing its ink. Keep game data, comparisons and BPS files private.

## Verification still open

No clean image application or new emulator or hardware session. Acquire native 640 × 240 evidence of controller states, the width table, the symbol texture and the panel edges. Check both US discs at 2 MB and 8 MB, cold boot, repeated submenu and field returns, controller changes, disc swap and memory cards. Items and Elements descriptions, Profile wrapping, alternate recovery text and live right-edge stats remain open. Keep the Status prototype and 0.999M diagnostic separate. No 1.0 designation.
