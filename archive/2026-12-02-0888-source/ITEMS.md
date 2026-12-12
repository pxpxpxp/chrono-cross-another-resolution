# Type 127 · Items heading and native glyph packets

December 12, 2026. Private US two-disc test from the December 2 .888 Lighter Pixel Font pair. All [Type 126](ORIGINS.md) improvements carry forward. The only new game code is in the Items description loop. No glyph artwork, button position, HP or party-card changes. Public releases and 0.999M remain separate.

## Visible change

The unique indented title with equals signs in slot 51 has 124 columns of compact ink inside a 256-column frame. The first line moves 38 columns right. This centers the drawn pixels, including both quotes. Its two body lines keep their original left edge. The measurements below use inclusive pixel indices at 640 × 240.

| Measurement | Type 126 | Type 127 |
| --- | ---: | ---: |
| Panel extent | 238–493 | 238–493 |
| Title extent | 266–389 | 304–427 |
| Left and right margins | 28 and 104 | 66 and 66 |
| Body X | 246 | 246 |

[Placement](description_origins.py) rewrites 19 words at 0x801e7784 through 0x801e77cc. The string index advances in the lookup delay slot. Only the transition from 153 to 154 selects the extra X offset. The loop uses the saved neutral color initialized at 0x801e7664. The title moves upstream of compact matching, so a fallback path would also move. The original source span after the change ends at X 453 exclusive. Check both paths live. Disk copies at sectors 980 and 5161 and staged overlays 6184 and 6188 agree.

## What the host executed

[Native trace](native_items.py) uses the cached graphics at LBA 5113 plus 0x43c10. The usfo directory at graphics offset 0x8d3c supplies real bearings, UVs, CLUTs and sizes. All 78 compact descriptors have corresponding native entries. Encoded byte 0x7f selects ID 95, UV 0x4dfa, which matches the second quote record. Byte 0x74 selects ID 84, UV 0x418b, an 8 × 16 sprite without a compact match. Its appearance is unknown.

The test steps from the Items prologue at 0x801e75d8 up to 0x801e785c. It includes the list selection, three indexed lookups, encoded loop and original quad writes at 0x801d562c. The host provides pointers, inventory state, name data, neutral brightness, the page offset and button responses. External linking and graphics calls are intercepted. The host submits the resulting description quads and modeled panel and button geometry to the compact transform. The private comparison shows linked text and rectangle bounds. It does not simulate texture opacity or capture a running game.

- [Items results](type127-items.txt) cover all 65 indexed triples. Slot zero draws no description. 57 triples produce 160 nonblank lines with at least three clear rows, no intersections with the projected panel borders and rightmost ink X 457. They use 8/8. Separate 6/8 and 7/8 runs check 7,468 adjacent pairs with at least one blank column. Only the first line of slot 51 changes. Slot 62 retains four clear columns between each button and label with all eight modeled mappings. The draw test covers all 15 cursor rows on both sides of the visibility threshold using synthetic names.
- [Inventory results](type127-inventory.txt) step 0x801e7318 with 68 injected flag patterns. Slots 54–60 can enter the list if their bits are set. All seven contain placeholder text and still fail compact admission. Normal acquisition and the on-screen fallback are unconfirmed. A second fixture combines 15 synthetic names beginning with M and 60 real description quads. Both builds admit 320 glyphs and reject 321. Moving the mock ordering table from 0x80070000 to 0x80090000 prevents the host state word at 0x8007238c from corrupting long lists. Real name data and a live ordering table are needed to determine whether the limit matters in play.
- [Replay](type127-tests.txt) covers independent rebuilds, generated-source replay, sector protection, CRC differences, overlay checks and 4,352 differential stat traces per disc. Both discs have identical relevant modules and cached inputs, so the host traces run once on the shared data.

## Reproduce

Use Python 3.11+, Pillow and liblz4. DISC1 and DISC2 are the two pinned Lighter Pixel Font BPS files. INPUTS contains the private Type 126 ZIP. Use new output directories.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test127 --items
python3 build_menu_type.py "$DISC1" "$DISC2" repeat127 --items
diff -r test127 repeat127
python3 test_menu_type.py "$DISC1" "$DISC2" test127 --items
python3 test_native_items.py "$INPUTS" test127
python3 test_inventory.py "$INPUTS" test127
python3 items_proof.py "$INPUTS" test127 private.svg
```

No clean BIN application, live emulator or hardware verification. Check both US discs at 640 × 240 in 2 MB and 8 MB, especially a full Items page, title, button mapping, returns to field, save/load and disc change. Elements, Profile and Customize need original long strings. Check the Controller suffix texture, alternate STAMINA RECOVERY drawing, HP, INNATE and right-edge stats on the same captures.
