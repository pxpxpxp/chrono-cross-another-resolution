# Type 126 · Equipment and Items description banks

December 12, 2026. Private two-disc test based on the pinned December 2 .888 Lighter Pixel Font pair. It keeps the Type 125 line spacing, moves the adjustment upstream, admits percentage descriptions and tightens verification with original text. Public releases and the 0.999M diagnostic are unchanged.

## Recovered data

[Bank reader](cached_text.py) resolves bytes directly from each BPS projection. The directory at LBA 5113, offsets 0x90 and 0x98, points to 0x806427a8 and 0x80645150 relative to cache base 0x80480000. The two lengths are 0x29a8 and 0x1500. The code checks both digests, all 16-bit offsets, string terminators and padding, with no guessed bytes. The Equipment and Items identification follows the cached content, three-string lookup structure, known first-line match and overlay callers. Live resource selection is still unconfirmed.

The host provides the two bank pointers, slot index, Items panel origin, descriptor-derived metrics and ordering tables. It steps the actual indexed lookup and encoded glyph loop. The sprite submission boundary is mocked. Then it feeds the resulting glyphs into packet preparation and follows the returned list as in [Type 125](DESCRIPTIONS.md). Results are conditional on these inputs. Presence in a table does not establish that an entry can be selected.

| Host coverage | Equipment | Items |
| --- | ---: | ---: |
| Indexed triples including slot zero | 256 | 65 |
| Nonblank lines | 405 | 181 |
| Linked lines at 8/8 | 405 | 157 |
| Rightmost projected ink X | 454 | 457 |
| Minimum clear rows between lines | 3 | 3 |
| Separate forced 6/8 and 7/8 adjacency checks | 13,198 | 7,354 |

Both paths skip slot zero. Equipment has 34 additional blank triples. Items slot 51 contains byte 0x7f. Slots 54–60 contain 0x74 in placeholder data. Their indexing and glyph calls ran with stand-in metrics for the unresolved symbols. All eight triples are excluded from visual results. The 40-byte Items lines at 75 and 81 end with padding spaces. A separate synthetic 40-glyph line still exceeds the 39-character record limit. This work does not add wrapping.

## Changes

- [Placement](description_origins.py) moves the second and third Equipment calls at 0x801e7028 and 0x801e704c from source Y 356 and 372 to 364 and 388. Both bytes were recoverable in sectors 980 and 5161 and both staged overlays. The Type 124 selector replaces the Type 125 per-record adjustment, preserving the Type 123 equipped-name offsets. No extra draw code runs for this placement. Indented and split lines now start on the same baseline as their fallback glyphs. A synthetic leading space or a 21-M third line previously left only four rows between baselines. The new step is 12. The 21-M case can still extend past the panel. Moving the overlay coordinates also affects any caller using those instructions before the compact renderer.
- The descriptor loop at 0x8018d738–0x8018d7ab now accepts the existing percent descriptor in mode 3 at raw Y 340–364 inclusive. Mode 7 retains its original 78 entries. Other paths retain 77. This applies to all admitted primitives in that band, independent of item ID. Previously, all ten percentage triples returned a null transform in the host test. The downstream appearance of that failure is unknown. The candidate emits all ten. All 267 previously linked triples retain their exact Type 125 masks.
- Only the small advance nibbles for the tall opening parenthesis and percent change, by one source unit each. The glyph art, including M, is identical. At forced 6/8 and 7/8 the previous advances gave 16 adjacent pairs without an empty column. All 20,552 tested pairs now leave at least one column. The natural runs used 8/8 throughout. A tight budget in another caller can change admission or fit and needs a live check.

[Bank tests](type126-banks.txt) · [Guard tests](type126-guards.txt) · [Build, hashes and replay](type126-tests.txt)

The [private proof generator](origin_proof.py) uses Equipment slots 8, 249 and 218 with the archived Menu Text Test panel. The top comparison uses Type 124 to show the spacing change retained from Type 125. The middle is a forced compact-scale comparison. Type 125 has no matched output to show for slot 218. The last panel shows Type 126 alone.

## Reproduction

Use Python 3.11+, Pillow and liblz4. Set DISC1 and DISC2 to the original Lighter Pixel Font BPS paths. INPUTS contains the extracted Lighter Pixel Font directory, private Type 124 and Type 125 ZIPs and the December 2 Menu Text Test ZIP. Use new output paths.

```sh
python3 build_menu_type.py "$DISC1" "$DISC2" test126 --origins
python3 build_menu_type.py "$DISC1" "$DISC2" repeat126 --origins
diff -r test126 repeat126
python3 test_menu_type.py "$DISC1" "$DISC2" test126 --origins
python3 test_origins.py "$INPUTS" test126
python3 test_origin_guards.py "$INPUTS" test126
python3 origin_proof.py "$INPUTS" test126 private.svg
```

Two byte-identical builds, generated-source replay and CRC differences passed for each disc. No clean BIN application or new emulator or hardware results. Check native 640×240 on both US discs, 2 MB and 8 MB, especially the noncached route, percentage rows, special symbols, Elements and Profile descriptions, Controller symbol opacity, HP and right-edge stats, repeated menu and field returns, memory cards and disc swap.
