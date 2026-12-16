# Another Resolution • R51 D42a

This branch preserves the six-pixel Party menu for the 2 MB build. The source rebuild uses the two BPS assets from the D41a patcher archive and reads the original U.S. disc images. It does not take previously patched disc images. The rebuilt program has not yet been run end to end. Keep the D41a package and a separate memory card backup.

## Reproduction

Run `python3 D42a.py` with Python 3.9 or newer, Tk, and liblz4. Select the D41a ZIP and two original U.S. single-track MODE2/2352 BINs. Choose an output location with 1.6 GB free. The command-line form accepts the ZIP, clean Disc 1, clean Disc 2, and a new destination directory in that order. The LZ4 high-compression output must match the original build. A different compressor version can produce a different hash. The builder rejects any mismatch.

## What changed

- The lettering and the angled selector lines were updated for Status, Elements, Equip., Items, Customize and Save/Load.
- The layout uses three whole labels and individual glyphs for the remaining choices. The texture packs the new glyphs into unused space. Three duplicate palette entries were consolidated after checking their 16-bit values for equality.
- The two LZ4 blocks retain the same compressed lengths and separate 128-byte suffixes. The sector replicas, including the partial read paths, must remain consistent. D41a battle logic is unchanged.

## Evidence from the original D42a build

Two Disc 1 emulator frame buffers matched the smaller mockup byte for byte. All six highlights were inspected. A cold boot reached the opening dream, Member’s Condition, shoulder switches, battle results and field return. A continuation from that run reopened Party, switched characters again and returned to the field. Twelve trials of 40 alternating taps settled, accepted another switch and returned to the field. Some intermediate taps were missed.

The original offline browser patch engine produced both expected BIN hashes and matching CUE files under Node. Disc 2 reached the disc prompt. Native macOS, MiSTer and Disc 2 gameplay remain unverified. The original desktop package verification was interrupted. These observations apply to the disc hashes below. The standalone package is pending.

| Output | SHA-256 |
| --- | --- |
| D42a-D1.bin | `c373d9dae47731b997cffd703a73adb41cbbf42edf55e4cb29de3a81bdcc33c2` |
| D42a-D2.bin | `499e2b41817be25e58132474fe733eec6855dca0f3e719f07aab23a45285a2e9` |
