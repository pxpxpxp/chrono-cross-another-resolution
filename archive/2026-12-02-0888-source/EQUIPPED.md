# Type 123 · Equipment name clearance

December 12, 2026. Private test build for US discs 1 and 2. Built directly from December 2 .888 Lighter Pixel Font. Carries forward [Type 122](SECTIONS.md), including the [Type 121](ROWS.md) captions, M.DEF. spacing and native pixel forms. Public releases are unchanged.

## Change

The archived Menu Text Test comparison shows four pixels of the descender in Mythril Mail on the divider. The same overlap occurs in the Type 122 packet projection. Type 123 raises the five equipped names two output rows. It also raises the Weapon heading one row so its p stays clear of the name below. The heading X coordinates, item widths, glyphs, party stats and HP are unchanged.

[Overlay and selector trace](name_caller.py) steps the menu coordinate loads starting at 0x801e59e8 and the populated item loop at 0x801e6668 with stub party, item lookup and text calls. The table at 0x801f2414 supplies X 42 and five row bases. The resulting calls use X 82, Y as below and color 0x808080. A second trace starts at 0x8018efe8 with a matched record, mock primitive and width. The link between those two stages still needs live observation. With a fitted width of 124, the parent font reproduces 259 Silver Swallow and 237 Mythril Mail pixels exactly through this route.

[Selector change](equipped.py) is confined to the original 35 words at 0x8018f7e4–0x8018f86f. It shares the existing register restores and adjusts the saved draw Y after halving, only for mode 3, X 82 and one of five exact source Y values. It does not test item IDs. Another matching record at those coordinates would also move. The only graphics change relative to Type 122 is the Weapon local Y at 0x3de6, from −2 to −4. No new allocation. The helper fingerprint and associated checksums are regenerated.

| Slot | Source Y | Alphanumeric ink Y | Divider Y | Clear rows above / below |
| --- | ---: | ---: | ---: | ---: |
| Weapon | 212 | 106–114 | 116 | 1 / 1 |
| Armor | 260 | 130–138 | 140 | 2 / 1 |
| Accessory 1 | 308 | 154–162 | 164 | 2 / 1 |
| Accessory 2 | 332 | 166–174 | 176 | 1 / 1 |
| Accessory 3 | 356 | 178–186 | 188 | 1 / 1 |

Ink and divider positions are projections on the archived 512 × 224 presentation grid using X −1, Y +2 calibration. The accessory positions use the projected row spacing. Punctuation can extend beyond this letter and digit envelope. The comparison estimates the background under the older letters. Silver Swallow goes from one to three blank rows below. Mythril Mail goes from touching the divider to one blank row above it.

## Host evidence

- [Both discs](type123-tests.txt) reproduced byte for byte across two builds. Generated-source replay against .888 checks 139 changed sectors per disc, CRC differences, sector protection, staged and cached copies and 4,352 differential stat cases per disc. Four source sectors still rely on inference as described in [Type 122](SECTIONS.md). No clean BIN application.
- [Type 122 comparison](type123-fields.txt) checks another 46 changed sectors per disc relative to that build. In 2,592 selector comparisons only the five expected Y positions moved. All 180 paired packet draws preserved ink under translation across two packet formats, six strings, five slots and three budgets. Final scales were 60 at 6/8, 40 at 7/8 and 80 at 8/8, including near-fit promotion. The tests include repeated M and descenders. They do not establish every possible item name or fallback.
- [Slash contours](type123-hp.txt) measure the white space on each of five shared scanlines, using the original slash mask, the existing three-column shift and the fitted Main origins from trace_fields.py. Median left/right gaps are 8/7 for 243 and 6/7 for 214 and 204. A one-column shift in either direction increases at least one imbalance from one to three. The 900 synthetic adjacent-digit pairs vary both width inputs from 8 to 10. No overlap on shared rows. Keep the existing slash until variable-length HP values can be observed live.
- [Overlay controls](type123-controls.txt) cover a different path from the compact caller that declined LF in [Type 122](type122-lines.txt). The loop at 0x801d5cb0 maps all letters and digits. CR and LF each reset X and add 18 to Y before conversion. CRLF adds 36. A tab sets the offset to 128. With mock advances 7, 9 and 12, all 28 chapter records from the graphics block produce the same calls as rendering the two halves separately with a line offset. Six menu strings and a 100-M stress string remain on a single line without controls. The loop alone does not wrap these inputs. The sprite sink is stubbed. These are controlled inputs and do not establish which of the 54 aligned call words execute, upstream splitting, real widths or final clipping.

## Live checks still needed

Obtain matched clean US inputs, then test both discs in 2 MB and 8 MB, native 640 × 240. Capture a full Equipment list with punctuation, long names, accessory slots, selection changes, fallback sprites and the right panel. Check cold boot, disc swap and repeated menu-to-field returns on emulator and hardware. Review Main HP extremes, Status right edges, actual Items, Elements and Profile descriptions, Customize paging, Controller analog suffix and titles, alternate STAMINA RECOVERY and memory-card chapter transitions. No new emulator or hardware results. Keep 0.999M Return-Safe and the Status prototype separate. This build has no 1.0 designation.

## Reproduction

Use Python 3.11+, Pillow and liblz4. INPUTS holds the original Menu Text Test ZIP, the Lighter Pixel Font ZIP extracted to a folder named after its stem, the original Lighter ZIP and the private Chrono_Cross_0888_Type122_Both_Discs.zip. DISC1 and DISC2 are the extracted Lighter Pixel Font BPS files. Use new output folders.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test123 --equipped
python3 test_menu_type.py "$DISC1" "$DISC2" test123 --equipped
python3 test_equipped.py "$INPUTS" test123
python3 line_controls.py "$DISC1" "$DISC2"
python3 hp_contours.py "$INPUTS" test123
python3 equipped_proof.py "$INPUTS" test123 equipment.svg
python3 build_menu_type.py "$DISC1" "$DISC2" repeat123 --equipped
diff -r test123 repeat123
```

Keep the patches, comparison and game files private. The repository contains only engineering source and test evidence for this change.
