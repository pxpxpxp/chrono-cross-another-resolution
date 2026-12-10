# Menu spacing audit

The [December 2 .888 party-card test](../archive/2026-12-02-0888-source/README.md) moves the ACC/AGL value anchor two pixels left on both discs. Its BPS output has been verified at the patch level. The notes below also cover the separate Status candidate.

The Status candidate on this branch aligns three pairs of labels and values. Each pair shares a left ink edge for the labels and a right ink edge for the values. For example, `MAG.` and `M.RES.` start at the same X, and their values end at the same X even when one value has three digits and the other has one. Measuring ink accounts for the narrower `1` and punctuation. The placement uses the existing per-column widths and leaves the original bounds, row coordinates and glyph renderer in place. The overall column positions can still vary between characters when their displayed values change the measured width.

The 192 helper has the right-edge change. A [host placement prototype with the recovered .888 glyphs](../archive/2026-12-02-0888-source/README.md#status-right-edge-placement) also passes at native scale on the 165- and 188-pixel panes. The .888 runtime still needs packet validation and integration.

The enlarged Serge card in the archived .888 comparison has three native pixels between the AGL value and M.RES. and five between M.RES. and its value. The M.RES. label already moved two pixels left in the parent Menu Text Test. Balancing its right gap alone would make the left gap tighter. Measure the complete ACC/AGL and MAG/M.RES. columns together with two- and three-digit values. The same capture shows very little air between max HP and INNATE on the lower party cards.

Typography218 is an earlier, separate Test206-derived line. Its archived PCSX-ReARMed captures and test report show two pixels of added vertical clearance at the populated Weapon, Armor and Accessory list rules. Its Weapon capture also shows a tight gap between the left panel’s three-digit max HP and INNATE and between the MGC value and M.DEF. Check for those conditions in .888 before transferring any earlier layout edits.

| Screen | Spacing to verify in matched 240p captures |
| --- | --- |
| Main and Status | Common label and value edges, equal space around the HP slash, clearance around INNATE, long character names, three-digit STR and M.RES, Profile title and rule |
| Equipment | Baselines and vertical rule clearance in all three lists, three-digit M.DEF, room around stat-change symbols and long item names |
| Items and Elements | Name and count separation, continuation lines, description wrapping and icon clearance |
| Controller, Customize and memory card | Title insets, prompt centering, column alignment and clearance for the longest visible strings |

Host checks use synthetic glyph metrics and native packet shapes. They cover every value from 0 through 999 in each field with varied neighboring values, both Status layout widths, and fallback for incomplete, duplicate and over-budget packets.

```sh
cd chrono_rebuild/font_audit/items_helper192
cc -O1 -g -fsanitize=address,undefined -fno-pie -no-pie test_stat_spacing.c -o /tmp/chrono-stat-spacing
ASAN_OPTIONS=detect_leaks=0 /tmp/chrono-stat-spacing
```

No new disc patch or emulator capture was generated for this change. The next runtime comparison needs both matching clean US discs and matched native 640×240 captures on standard and expanded RAM.

## Recovered inputs

- `Chrono_Cross_0.888_Lighter_Pixel_Font_Both_Discs.zip` contains both standalone patches, source and SwanStation route inputs. Both patch SHA-256 values match its manifest. The archived runtime evidence covers Disc 1 Main, Equipment, Status and field return on 2 MB and 8 MB, and Disc 2 boot and opening only.
- `Chrono_Cross_0.888_Menu_Text_Test_Both_Discs.zip` is the Lighter Pixel Font build’s verified parent. Its M.RES. coordinate change covers the standard, expanded and staged resource copies. Future geometry changes need to account for all of these paths.
- `ChronoCross_0999M_ReturnSafe_Test_Both_Discs.zip` is the existing 8 MB freeze diagnostic. It disables the field-picture VRAM bridge in 0.999k with one branch but retains the room cache. Its prior results verify both disc patches. Emulator and hardware reproduction remain open.
- Both .999L experimental patches were rebuilt from hash-verified .999k inputs with the repository’s reproducer. Both matched the archived expected patch hashes.
