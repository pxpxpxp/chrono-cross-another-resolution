# .888 party card spacing test

## Main HP experiment

The December 12 experimental BPS pair uses the exact December 2 Lighter Pixel Font patches. On layout 0 the renderer moves the two HP values and the ACC/AGL values two pixels left. Only the corresponding slash moves three pixels left. On the archived Serge crop this predicts 4 px on each side of the slash and 8 px before INNATE. The experiment retains the original bitmap font, coordinate grid and stat formats. The Status right-edge prototype and Equipment rule experiment remain separate.

### Callers and scope

The overlay contains seven direct calls to `0x801d6f90`. The three-card loop at `0x801d9f48` passes layout 0. The calls at `0x801dccac`, `0x801dead8` and `0x801df390` pass 1. The calls at `0x801dec68` and `0x801df56c` pass 16. The call at `0x801e669c` adds two to a state value. The new code checks the actual layout argument. Any call with layout 0 takes the new path.

| Layout | Graphics list | Slash offset | Movement |
| --- | --- | --- | --- |
| 0 | 7 | `0x3514` | 3 px left |
| 1 and 16 | 52 | `0x4138` | 0 |
| 2 | 47 | `0x3b60` | 0 |
| 3 | 110 | `0x5f18` | 0 |

The earlier HP audit tried three slash offsets. The dispatch table at `0x801f20dc` and the sprite lists at graphics base `0x3090` identify four different layouts. The new builder edits one slash and eleven instructions. It uses two load-delay slots, shortens the STR clamp and computes a temporary X coordinate in saved register s4. All other fields use the original X coordinate.

### Sector recovery and testing

The builder obtains the code from the staged overlay and the graphics from the expanded RAM bank. It reverses the three earlier coordinate edits in these copies to recover the relevant payloads of source sectors 938 and 1062. It reconstructs Form 1 checksums with the repeated data subheader. For each affected partially mapped target sector (948, 5129 and 1074), the baseline must match the full reconstructed sector from byte 16 onward, including four independent EDC bytes and at least 30 parity bytes present in the archived BPS. The first 16 bytes are outside Form 1 checksum coverage and the patch preserves all their mappings.

Both staged overlays grow from 72,360 to 72,392 padded bytes. Both catalogue padding counts go from 171 to 167. Each staged graphics block still occupies 18,064 padded bytes. Each candidate changes 152,714 raw bytes across 81 sectors, mostly from recompression. The builder checks unaffected BPS source mappings, target-copy dependencies and changed literals.

The two builds use identical decoded card code. A host instruction test on the shared block compared 4,352 cases across layouts 0–16 and every STR byte, including load and branch delays and stubbed formatting/drawing calls. Both full-length generated-source replays passed the CRC difference check, sector checks and decoded copy comparisons. Clean US BINs were unavailable. Absolute output checksums on clean media, live 640 × 240 output, both RAM configurations and physical hardware still need verification.

| Disc | Experimental BPS SHA-256 |
| --- | --- |
| 1 | `cc6931b1d5880827247fcf61eec70bf47f2ae82bc6b831e68e69ec85b6495afb` |
| 2 | `f390c7a7d15a5b7fdf8d87c9b9025cb7555b266d707480b805bdbf51785a0b8c` |

Run in this directory with Python 3 and system liblz4. Add `--clean /path/to/US1.bin /path/to/US2.bin` to the build command for full source SHA-256 and BPS replay checks. Apply each experimental BPS directly to its corresponding clean US BIN.

```sh
python3 build_party_hp.py /path/to/Pixel_Font_Disc1.bps /path/to/Pixel_Font_Disc2.bps ./hp-test
python3 test_party_hp.py /path/to/Pixel_Font_Disc1.bps /path/to/Pixel_Font_Disc2.bps ./hp-test
```

## Earlier ACC/AGL experiment

The December 2 Lighter Pixel Font capture shows the AGL value three native pixels from M.RES. The space from M.RES. to its value is five pixels. This test shifts the shared ACC/AGL value anchor from the card origin plus 93 to the card origin plus 91 pixels. The measured AGL-to-M.RES. gap would increase from three to five pixels for the captured Serge card. The space after the AGL label would decrease by two pixels. Check that trade-off with one- and two-digit values on other cards.

The candidate uses the existing Chrono Cross glyphs and `%2d` formatting. The command stream equivalence check scopes all changes to the Main menu value anchor at `0x801d7254` and the associated EDC/ECC. The right-edge Status placement in `items_helper192` still needs a separate .888 port.

## Reproduce

Pass the exact two standalone BPS files from the December 2 Lighter Pixel Font archive. The tool verifies their SHA-256 hashes and keeps the archived files intact.

```sh
python3 archive/2026-12-02-0888-source/party_spacing.py \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc2.bps \
  ./party-spacing-test
```

Apply each output BPS directly to its corresponding clean US single-track MODE2/2352 BIN. The source CRCs are `A07898CC` for Disc 1 and `C7F6AB73` for Disc 2. Use a cold boot with a copy of the memory card.

| Disc | Changed sectors | Test BPS SHA-256 |
| --- | --- | --- |
| 1 | 948, 5129, 1151, 127704 | `8bc04164a6d60cfb78d05f4b43fe1b48ac49af6524e21b734fd65956bb10c4b3` |
| 2 | 948, 5129, 1151, 126868 | `8778a3e834ba93dc9c18a4f1706eb16ef97547fb9e95126e9376a34a47eafab6` |

Each disc changes 148 raw bytes across the direct, expanded RAM and two staged copies. Four bytes are menu payload or compressed literals. The remainder is sector EDC/ECC. Both staged overlays were decoded before and after the edit and differ at exactly one byte each. A BPS command-stream comparison verified the changed-byte set and the unaffected source mappings. The December 2 Menu Text Test parent archive also matched both of its published checksums and was used to confirm the history of the M.RES. placement.

Clean disc images and the emulator were unavailable for this pass. Candidate boot, the expected visual clearance, other screens, disc swaps and physical MiSTer behavior still require runtime evidence. Compare the original and test captures on each disc in 2 MB and 8 MB modes before extending the change. The next spacing issue on Main is clearance between max HP and INNATE.

## HP row investigation

The archived Serge crop has roughly 5 pixels before the slash, 3 after it and 6 from max HP to INNATE. I tested a layout moving the HP values left two pixels and the three party slash descriptors left three pixels. For that crop, the predicted gaps are about 4, 4 and 8 pixels. These are geometry estimates from the existing capture. Other digit combinations and card layouts still need captures.

The staged graphics on both discs use one compressed byte for five coordinates: three party slash descriptors, a fourth slash and a sprite with a different texture and Y. Editing that compressed byte in place would move all five. Recompressing just the three intended slash coordinates round-tripped and preserved the 18,064-byte padded size on both staged paths per disc. The two HP number anchors also round-tripped within their existing 72,360-byte padded blocks. The in-place decoder checks passed for all eight compressed blocks.

No HP candidate BPS was emitted. The archived BPS pair references clean disc bytes for the direct graphics and current HP coordinates. End-to-end verification needs the corresponding clean US BINs to validate and reseal those sectors. The number renderer is shared, so verify caller modes and the fourth slash before finalizing Main-only behavior.

```sh
python3 archive/2026-12-02-0888-source/audit_hp_spacing.py \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc2.bps
```

## Status right-edge placement

The host prototype measures ink from the actual .888 Lighter Pixel Font glyph rectangles. It uses the renderer's accumulated pen and eighths scaling so fractional advances are rounded at the same point as the game. Both discs carry identical font code and data across five direct, expanded RAM and staged copies. The two staged graphics lists also match the expanded RAM copy.

| Status pane | Scale | Minimum label-to-value gap | Worst width | Result |
| --- | --- | --- | --- | --- |
| 165 px | 8/8 | 3 px | 168 px | Exceeds the pane in the widest case |
| 165 px | 8/8 | 2 px | 165 px | Fits |
| 188 px | 8/8 | 3 px | 168 px | Fits |
| 188 px | 9/8 | 3 px | 184 px | Fits |

The prototype keeps a five-pixel minimum between columns. At native horizontal scale all 24,000 cases passed across both font roles and both pane widths with the chosen gaps. Each field was exercised from 0 through 999 while the other fields used the widest allowed numbers. Because a column's required width only increases as either value widens, the all-widest test bounds arbitrary combinations.

The .888 graphics lists put M.RES. at relative X=112. The 192 packet matcher expects absolute X=156, equivalent to relative X=114 with the original 42-pixel offset. Check the .888 live packet transform and bind the new anchor before reusing that matcher. Integration also needs to confirm the pane bounds and glyph role at the actual renderer call. This is a verified host placement using .888 binary inputs. No Status disc patch or fresh capture was generated.

```sh
python3 archive/2026-12-02-0888-source/status_spacing.py \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc2.bps
```

### Inspect a live Status frame

Disassembly of the archived .888 module confirms the Status-specific entry at `0x8018c5dc` sets mode 1 and loads the buffer from `0x801f405c`. It accepts buffers at `0x80072f18` and `0x8007ee88` and offsets the ordering-table root by `0x86c` before calling the renderer. `status_packets.py` mirrors that selection against an immutable RAM dump. It checks packet shape, clip state, glyph identity and digit continuity before reporting draw positions. It rejects the old M.RES. anchor, incomplete rows and mixed value colors.

The archived SwanStation routes captured Status images at frames 9520 and 9700 on 2 MB and 16420 and 16600 on 8 MB. Add those frame numbers to the corresponding route's `ram` array for a new replay. Keep the RAM files private. Run the script with the US disc number, its exact December 2 BPS and a Status RAM dump. The output is a placement plan and the source packet addresses for inspection. It does not modify RAM or a disc.

```sh
python3 archive/2026-12-02-0888-source/status_packets.py 1 \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps /path/to/ram9700.bin
python3 archive/2026-12-02-0888-source/test_status_packets.py \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc2.bps
```

The host test covers both ordering-table buffers and both RAM sizes with generated packets and verified glyph data from both discs. No live game RAM was available. The first real replay may identify additional packet variants to accommodate before integrating the layout.

## Equipment list rules

The .888 showcase at 66 seconds shows the same Equipment screen in 2 MB and 8 MB with empty list rows. The older Typography218 capture demonstrates how lowering the list rules clears populated names. The .888 Lighter Pixel Font archive records its Equipment replay at frames 8550 and 15450, but supplies no populated Equipment frame for this build.

I mapped eleven rules each for Weapon, Armor and Accessories in the exact .888 graphics block on both discs. The prototype moves their source Y by four lines, corresponding to two output lines at the 240p transform. The decoded diff is exactly 33 coordinate bytes. It preserves each rule's width, the row pitch and the texture identity. The staged blocks grow from 18,064 to 18,104 bytes, fit their original nine sectors and pass the in-place decode check. The catalogue padding must change from 46 to 41 eight-byte units if this edit is integrated. Some current compressed literals feed up to sixteen bytes, including positions outside the rules, so a literal-only rewrite would move unrelated content.

All 33 direct rule bytes are clean-source references in the archived patches. Building the complete candidate needs the verified clean US BINs and fresh captures of the populated lists on both memory configurations. The measurement tool also confirms the M.DEF. label at X=86 in the relevant source templates and measures name ink in both .888 compact font roles. Silver Swallow measures 85–87 pixels and Mythril Mail 66–67 pixels at native horizontal scale. These widths can be compared against actual clipping and count positions from a live capture.

```sh
python3 archive/2026-12-02-0888-source/equipment_spacing.py \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps \
  /path/to/Chrono_Cross_0.888_Pixel_Font_Disc2.bps \
  --name "Silver Swallow" --name "Mythril Mail"
```

The local builder accepts a matching clean US BIN and the corresponding archived .888 Lighter Pixel Font BPS. It checks both input hashes, reads the patched target from the clean source, and reseals all changed Mode 2 Form 1 sectors. It updates both staged catalogue entries and replays the baseline and candidate BPS streams to verify the intended byte differences before writing the experimental BPS. The clean BIN is read-only, and the builder produces no BIN.

```sh
python3 archive/2026-12-02-0888-source/build_equipment_spacing.py 1 \
  /path/to/Clean_US_Disc1.bin /path/to/Chrono_Cross_0.888_Pixel_Font_Disc1.bps \
  ./Chrono_Cross_0888_Equipment_Experimental_Disc1.bps
python3 archive/2026-12-02-0888-source/build_equipment_spacing.py 2 \
  /path/to/Clean_US_Disc2.bin /path/to/Chrono_Cross_0.888_Pixel_Font_Disc2.bps \
  ./Chrono_Cross_0888_Equipment_Experimental_Disc2.bps
```

For the host tests, the real .888 Equipment assets were placed in generated disc sectors. Both fixtures reproduced all four graphics copies, both catalogue changes and 14 valid changed sectors. Floating IPS independently applied both synthetic candidates and produced the expected bytes. The BPS tests covered nested and overlapping target copies. The original clean BINs were unavailable, so there are no new playable patches or runtime results.
