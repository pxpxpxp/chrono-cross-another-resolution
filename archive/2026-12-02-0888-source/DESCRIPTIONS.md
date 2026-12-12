# Type 125 · Equipment descriptions

December 12, 2026. Private two-disc candidate based on [Type 124](CONTROLLER.md). The Equipment description continued every eight output rows. Lowercase descenders can extend to the ninth row. The matched text now uses the same 12-row interval as the Items fixture. The first line stays in place.

| Indexed text call | Source X | Source Y | Type 124 output Y | Type 125 output Y |
| --- | ---: | --- | --- | --- |
| Equipment at 0x801e6fe0 | 288 | 340, 356, 372 | 170, 178, 186 | 170, 182, 194 |
| Items at 0x801e7788 | 246 | 334, 358, 382 | 167, 179, 191 | 167, 179, 191 |

## Scope

[Selector](description_fit.py) changes only the output Y of mode 3 matched records starting at X 288 with Y 356 or 372 and end X at most 500. It uses the existing code space, preserves the source Y for matching and keeps the five Type 123 left-panel offsets. It uses coordinates, so any other record matching those conditions also moves. No change to font art, spacing tables, HP, INNATE, the Controller suffix, the raw overlay coordinates or the record capacity.

A 21-M stress test caught a split in the first prototype. The first 20 characters formed a record ending at 508. The last character took an independent route. The end guard keeps the original Y in that case. Four overflow tests now agree with Type 124. The guard does not fit arbitrary long text to the frame. Check mixed fallback and matched lines, leading spaces, nonstandard colors, icons and partial records in live menus. A continuation outside the guard could keep the old baseline alongside a shifted line.

## Evidence

- The [overlay test](description_overlay.py) runs the indexed lookups at 0x801d68a8, the encoded loop at 0x801d57c4 and its caller. It uses synthetic banks and metrics derived from the glyph descriptors. Sprite submission at 0x801d562c is stubbed. The Items fixture supplies the two panel constants after checking their instructions. Each path looks up three separate strings. CR, LF, tab and F1 plus a payload byte each advance four units in the tested encoded loop. The ASCII CR/LF behavior at 0x801d5c04 does not apply here.
- The [packet trace](description_records.py) supplies synthetic ordering tables constructed from those glyph calls. It runs 0x8018a498 through preparation at 0x8018cdd4, sorting, record construction, transform and the linked output. Each emitted rectangle is checked against the returned list. This exercises the extracted CPU code on a host. It does not run the PSX GPU.
- The Menu Text Test parent matches 444 archived description pixels and 306 STAMINA RECOVERY pixels on the comparison grid. The synthetic companion text draws in one run under mode 3 and 23 individual draws under mode 2. Both recovery descriptors and both sprite and quad inputs preserve the label. This match does not establish which packet sequence ran in the capture.
- The [fixture](test_descriptions.py) uses the archived first line plus two synthetic continuations. Two shared ink pixels become zero. Three empty scanlines separate each pair. The last ink maps to grid row 204 with five clear rows before the border at 210. The [local figure](description_proof.py) replaces the archived first line with the two projected variants. It is not a new emulator capture.
- 7,034 comparisons retain all observed selector arguments. Six receive the intended Y changes. Both packet formats at 6/8 and 7/8 retain at least one empty column across 512 sampled letter boundaries, including repeated M. These tests use controlled widths. They do not establish coverage of all live instances.
- Narrow i probes in modes 2–8 accept 39 characters. A 40th flags failure. Two 20-character rows sort correctly. Modes 3 and 4 return a null transform on the 40-character test. The downstream display after rejection remains unverified. The two memory bounds are arguments to the preparation routine only. The full path passes the game's 2 MB bound.

## Reproduce

Use regular Python 3.11+, Pillow and liblz4. Set DISC1 and DISC2 to the December 2 .888 Lighter Pixel Font BPS files. INPUTS contains the extracted Lighter Pixel Font directory named for the original ZIP stem, the Menu Text Test ZIP and the private Type 124 ZIP. Start with unused build paths.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test125 --descriptions
python3 build_menu_type.py "$DISC1" "$DISC2" repeat125 --descriptions
diff -r test125 repeat125
python3 test_menu_type.py "$DISC1" "$DISC2" test125 --descriptions
python3 test_descriptions.py "$INPUTS" test125 --proof private.svg
```

[Build and replay](type125-tests.txt) · [Packet results and SHA-256](type125-records.txt)

Both standalone BPS files reproduced byte for byte. Synthetic source replay, CRC differences and staged copies passed. No clean BIN application, new emulator session or hardware test. Obtain native 640×240 captures on both US discs at 2 MB and 8 MB. Exercise three populated lines and selection changes, mixed fallback, repeated submenu and field returns, disc swap, save and load. Identify the actual Elements and Profile description banks and their drawing routes before generalizing. Controller symbol opacity, HP contours and right-edge stats still need live evidence. Keep the 0.999M diagnostic separate.
