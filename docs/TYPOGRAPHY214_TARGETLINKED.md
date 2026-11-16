# Typography214 — target-linked research checkpoint

**Status:** PS1 MIPS-I source/link milestone completed. This is **not a playable disc patch or release**. Test206 is unchanged and remains the user's hardware-validated two-disc baseline.

## Recovery source
- Restored checkpoint79 full source + cumulative checkpoint162 delta.
- Standalone artifact in the development conversation: `ChronoCross_Typography214_TargetLinked_Development.zip`.
- Artifact SHA-256: `b58fe1bc55ed50d9619a184b791266f2e46cbd9bcb18bd2deb203cde7dd533f4`.
- Unified source patch in that ZIP: `TYPOGRAPHY214.patch`; SHA-256 `18fe2e96fee946f7f4a2408fb756b20ca0230875dadc8cfc42a13e18f30b60af`, with exact source round-trip across eight files.
- The ZIP contains all modified standalone party/shop/title sources, the MIPS-I ELF and raw module binaries, manifest/checksums, nine host tests, build scripts and clearly marked PRE-214 reference screenshots. The ZIP does not contain original discs, gameplay bitmaps, BIOS, save-state data or installed BPS output.

## Completed
- Retained 10-row, source-native Chrono Cross pixel glyphs across converted party, shop and title/name-entry text paths, including the capital-S contour correction and unchanged horizontal advances.
- Strict PS1 MIPS-I links on Clang/LLD with the original allocator windows unchanged. IMPORTANT: LTO links require `--plugin-opt=mcpu=mips1` to avoid silently generating MIPS32 code.
- Party helper at 0x8018e220..0x80199208: 1,272 bytes spare.
- Shop at 0x801a9000..0x801acf00: 96 bytes spare.
- Title font at 0x801f4f10..0x801f5210: 11 bytes spare; title stage at 0x801f5340..0x801f5fa8: 16 bytes spare.
- Nine host test executables pass; 168 synthetic party glyph/role cases; 6,014 title glyph-row cases; 4,608 forward-DMA-copy equivalence cases.
- A fresh ZIP extraction reproduces identical ELF/BIN SHA-256 outputs and repeats all host tests.

## Outstanding release gates
- Original revision-checked private Disc 1 and Disc 2 inputs, the exact Test206 baseline, the previous runtime ELF/ownership hook requirements, and a PS1 emulator are not present in this tool environment.
- **No Typography214 BPS files were built.** Shop/title modules are independently compiled experimental code, not installed in the confirmed Test206 patch.
- No genuine 214 emulator screenshots exist. Older 192/212 captures remain reference-only.
- Dense status/menu parity, multiline clipping, alternate merchants/title variants, late-game scenes, save/load, movies, and both discs' runtime/physical CRT behavior require fresh tests. All 480i paths and every menu cannot be declared complete.
- Do not widen any owned-memory, hash, source-revision, EDC/ECC, clip, allocation or runtime guard to force integration.

This branch intentionally holds a **status checkpoint** without merging incomplete prototypes into `main`; resume from the source artifact named above and the repo's existing `docs/TEST206_AND_DISC2.md`.