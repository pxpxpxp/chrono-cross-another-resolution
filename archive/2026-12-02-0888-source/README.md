# .888 party card spacing test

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
