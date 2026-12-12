# Type 122 · Equipment headings and menu text dispatch

December 12, 2026. Private test candidate for both US discs, built from the pinned December 2 .888 Lighter Pixel Font pair. [Type 121](ROWS.md) remains the comparison point. The main and font modules are byte-identical to Type 121, including M, the compact spacing safeguards, Controller captions and M.DEF. placement. The public release is unchanged.

## What changed

The patch changes three X coordinates in the Equipment graphics data. No new code runs on the console. Both staged copies and the direct and cached data carry the edits. The coordinates below use the archived presentation grid and the same X −1, Y +2 calibration as [the earlier field checks](trace_fields.py). The panels use synthetic origins chosen to match the archive.

| Field | Graphics offset | Old local X | New local X | Projected Type 121 ink | Projected Type 122 ink |
| --- | --- | ---: | ---: | --- | --- |
| Weapon | 0x3de4 | 32 | 35 | 73–113 | 76–116 |
| Armor | 0x3f08 | 35 | 35 | 76–110 | 76–110 |
| Accessories | 0x4014 | 33 | 35 | 74–142 | 76–144 |
| Weapons, first part | 0x47e0 | 32 | 35 | 284–324 | 287–327 |
| Weapons, final s | 0x47b0 | 78 | 78 | 329–334 | 329–334 |

The dispatcher recognizes the final s by pointer. It moves that letter left by one pixel and up two rows. The new prefix leaves one empty column before the s, down from four. Each heading retains at least two blank columns before the modeled start of its rule. Review the original texture fallback during transitions. The new coordinates also move the underlying sprite if replacement is bypassed.

## What the tests cover

- [Patch replay](type122-tests.txt) compares each standalone candidate with December 2. [Differential replay](type122-fields.txt) compares each with the pinned Type 121 patch. Rebuilding twice produced identical BPS files. The decoded graphics differ from Type 121 at exactly three bytes. The BPS target changes span ten sectors per disc including compression and parity. The synthetic source now uses four inferred sectors. [Recovery](section_fit.py) restores the older M.RES. X at source sectors 1063 and 1064 and checks the reconstructed target against EDC and parity evidence for 1075 and 1076. Arbitrary bytes fill unresolved source regions during replay. A clean source hash and real target CRC still need verification.
- [Sprite traces](sprite_trace.py) start at 0x8018f0bc with a mock draw context, UV, palette, dimensions and page from the graphics records. The CPU executes the overlay bucket lookup, string selection, width caller and packet output. The tests stop on draw return or a lookup miss. They do not run a full frame. The two 118-column STAMINA RECOVERY records at 0x3af4 and 0x40d8 yield identical masks in mode fixtures 2 and 3.
- [Capture matching](test_sections.py) reproduced eight additional masks from the archived Disc 1 Menu Text Test Equipment comparison with the parent font. The five heading masks use sprite lookup. Silver Swallow, Mythril Mail and the description use fitted role-1 draws. The measured 512 × 224 grid is a reconstruction from the comparison image. The parent archive records earlier emulator work only.
- The two-row Customize test enters at 0x80190414. Both rows match the game's checks for 15 choices in two packet modes. The final override draws all 60 at 8/8. “Our Favorite Martian” fills all 136 columns including quotes. The ampersand in “Snakes & Orbs” reaches one row above the nominal origin but leaves four blank rows below the preceding line. The earlier fit-loop estimates alone did not predict final scale.
- The [line tests](type122-lines.txt) probe both sides of the single-line caller's budget thresholds with packet counts and horizontal bounds. For example, the 27-character description first draws at 116 pixels, reaches 7/8 at 136 and 8/8 at 146 with the near-fit left shift. Eight LF probes return no partial draw. The game may split lines upstream. Actual description paging, line breaking and the complete localized text inventory remain open.
- For the analog Controller label, the 40-pixel sprite request fails while two records resolve to empty strings and the closing parenthesis draws separately. This does not prove a live omission. The other caller depends on the stock width table at 0x80072580. With a mock advance of 6 the prefix moves left six columns. With 7 it starts at the supplied X. A separate 12 × 6 sprite at 0x50c4 starts at local X 195 before the suffix at 206. Capture this whole row and the fallback path before moving either fragment. Profile moves left one column in the tested fixture. The exact Elements title pointer activates the X 357 to 332 correction at Y 12.

## Next checks

Four pixels of the y in Mythril Mail occupy rule row 140 in the archive and the role-1 projection. Raising that line by two rows leaves one blank row before the rule and two after Armor. No item name moved in this build. Trace the dynamic item-name caller before applying that change to populated rows. The separate right-list rule prototype is excluded. HP and INNATE retain the Type 121 placement. The three Main party cards still have different slash asymmetries.

No fresh emulator or hardware run. Capture both US discs at native 640 × 240 with 2 MB and 8 MB. Include menu opening, repeated return to field, occupied Equipment lists, Controller, Profile, long Items and Elements descriptions, Customize and memory cards. Check fallback sprites, both disc boots, disc swap and repeated submenu return before a final label.

## Reproduce

Use Python 3.11+, liblz4 and Pillow. INPUTS contains both original ZIPs, the extracted Lighter Pixel Font folder named after its ZIP and the extracted private Type 121 folder. DISC1 and DISC2 point to the two original Lighter Pixel Font patches. Use a fresh output directory.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test122 --sections
python3 test_menu_type.py "$DISC1" "$DISC2" test122 --sections
python3 test_sections.py "$INPUTS" test122
python3 line_fit.py "$DISC1"
python3 section_proof.py "$INPUTS" test122 equipment.svg
```

The local comparison overlays measured host rectangles on the older Equipment grid. It estimates background where lettering moved and fits the item names to the archived locations. It is a projection. Keep the comparison, private patches and all game data outside the repository.
