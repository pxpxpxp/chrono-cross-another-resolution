# Test206 and Disc2 validation snapshot

Private source/test-notes backup, not a release publication. Test206 was explicitly approved and delivered separately as an experimental two-disc PVM test. Final appearance, full-scene and hardware validation remain open. No BPS patch, ROM, disc image, memory card, RAM/state, screenshot, native font bitmap, or vendor binary is included here.

## Current tested implementations
- Disc1 candidate195: resident game-side GP1 standard-writer guard plus retained192 menu integration. This is the Disc1 content in Test206.
- Disc2 candidate204: independently revision-checked port of the four changed native files and owned helpers. The original Disc2 counterparts were verified identical before transplantation; all other native Disc2 files/metadata and sector identities were checked. This is the Disc2 content in Test206, not the earlier guard-only203 visual failure.
- `disc2_203`, `disc2_204`, `disk_swap205`, `pvm206`, `disc2_attract207`: reproducible source, hashes, independent readback/patch verification and bounded emulator evidence.
- `video_range202`: read-only diagnostic changes and parser, not a distributed emulator or game-mode rewrite.

## Scope and gaps
Native cold boot, title/card selection, reverse-disc load request and standard frontend Disc2-to-Disc1 swap into worldmap were tested. Post-swap Main helper identity and native reset/movie were checked. Extended Disc2 opening/attract observed7141 live progressiveNTSC mode writes with216/240 active windows. This is bounded evidence, NOT whole-game proof. BIOS/frontend startup defaults are separately classified; the game patch does not modify them.

No authentic lateDisc2 save was available. Late gameplay, story Disc1-to-Disc2 transition, endings/credits, genericGameOver, every scene, physicalPVM/MiSTer/PlayStation, and final visual parity remain unverified. Some typography is still narrow/crowded. Source scans do not establish the absence of every computed/encoded alternate video writer.

## Explicitly source-only work
`title_master198` includes a corrected59-glyph collector (three ellipsis glyphs were previously omitted). Root40 code growth is blocked by an adjacent live native allocation; the824-byte prior linked deficit is unresolved. `main_single208` is a single-party two-column layout prototype with host/retained-packet tests only; inherited clipping, atomic fallback and production code-size integration are unresolved. Neither prototype is an installed successor or visual-parity claim.

Build scripts retain private dependency paths. Separately supplied compatible original media, toolchains and prior private baseline inputs remain necessary. Never relax source/hash, ownership, clipping, bounds or storage guards to force an experiment. The pre-existing archive is the historical192-era filtered source snapshot; subsequent work is directly browsable in this tree rather than silently rewriting that archive.
