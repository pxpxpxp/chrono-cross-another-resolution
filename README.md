# Chrono Cross: Another Resolution

**Another Resolution redraws Chrono Cross’s interlaced PlayStation menus in native 240p.** That reduces text shimmer on a PVM and avoids the display resync some scalers need on the converted menu paths. The patch also improves menu text spacing and makes many repeat menu loads faster. Display resync and in-game loading are separate improvements.

## Latest public build: 1.5 R49 Beta

[Download R49 Beta: both U.S. disc patches](https://pxpxpxp.github.io/chrono-cross-another-resolution/another-resolution-1.5-r49.zip) · [Watch stock PS1 vs. R49 at standard 2 MB](https://pxpxpxp.github.io/chrono-cross-another-resolution/#showcase) · [Direct MP4](https://pxpxpxp.github.io/chrono-cross-another-resolution/ps1-vs-r49.mp4) · [Project site](https://pxpxpxp.github.io/chrono-cross-another-resolution/)

The ZIP contains a BPS patch and CUE for each U.S. disc, an M3U playlist, verification tools and test data. R49 reuses a party portrait to avoid a repeat read. In the video, all three portraits appeared in **8 frames on R49 and 126 on stock PS1**. The two runs used identical inputs and had different third party members.

In 512 matched Disc 1 openings on PCSX-ReARMed, the median fell from 20 frames on R48 to 15 on R49. Reopening after Status improved from 26 to 11 frames. Canceling the character picker cost one extra frame at the median. The comparison is part of 2,048 completed R49 openings in Fort Dragonia.

**Beta scope:** Disc 1 gameplay was tested in software emulation. Disc 2 gameplay, MiSTer, and original PlayStation hardware are not verified. The comparisons do not establish that every 480i switch is gone.

## Install

1. Back up your memory card. Start with clean U.S. single-track MODE2/2352 BINs: Disc 1 CRC32 `A07898CC`; Disc 2 CRC32 `C7F6AB73`.
2. Apply each BPS to its matching clean disc. Do not stack patches. Name each output BIN exactly as specified in its included CUE.
3. Boot the CUE or the included M3U at standard 2 MB. Load your in-game save rather than an old emulator save state.

<details>
<summary>Development archive and rebuild notes</summary>

## Where to resume

- [0.999L experimental checkpoint](archive/2026-11-24-0999L-source/README.md): source-only rebuild from verified 0.999k patches, validation limits, and fallback guidance. This is not a release.

Start with `docs/TEST206_AND_DISC2.md` for current195/204 implementations, Test206 verification, Disc2 source/runtime evidence and explicitly uninstalled198/208 prototypes. The older192 checkpoint below remains relevant to the retained menu appearance.

- `chrono_rebuild/font_audit/integration192/` and `items_helper192/`: S-corrected 8px experiment derived from the consistent 9px master.
- `integration186/` and `items_helper186/`: retained 9px Status baseline with native turquoise grid restoration.
- `integration187/` and `items_helper187/`: separate footer experiment, host-tested; not merged into 192.
- `candidate128/` and `chrono_rebuild/tools/party128_candidate.c`: own-source seed for the earlier private baseline.
- `master192/`, `status_small192/`, and other selected audit directories: font and integration test sources/results.
- `archive/development-source-history.tar.gz`: complete filtered own-source development history, including superseded experiments. Extract into a separate working directory. It is source text only, not a binary/game patch.
- `SOURCE_MANIFEST.json`: SHA-256 and size inventory from the sanitized snapshot.

## Verified checkpoint, not a completion claim

Revision 192 has passed retained-memory host tests and eight emulator scene/lifecycle identity, allocation, tail, release, and repeat-region checks. The capital S contour correction is represented in its source. This is **not** full visual parity, all-menu coverage, or hardware validation. Dense Status statistics, mixed footer typography, broader menu coherence, long values, and actual CRT/MiSTer behavior remain open. Goal mockups are proposals, not implemented screenshots.

## Rebuilding and resuming

This is a resumable research-source backup, **not yet a clean standalone build**. Existing scripts contain their original workspace-relative paths and expect a separately retained, privately generated revision-128 baseline disc, previous `party128.elf`, Zig toolchain, emulator, runtime harness, and disposable test fixtures. The original game is not supplied by this repository. Do not download or distribute it through this project.

Read `docs/RESUME.md` before building. Do not run historical scripts indiscriminately: many are superseded experiments. Keep original media and saves read-only; use disposable copies. Validate the exact revision and output hashes before any test patch. Never weaken ownership, bounds, storage, EDC/ECC, or wrong-source guards to force a build.

</details>

## Attribution

This is an unofficial fan project. See [third-party notices](THIRD_PARTY_NOTICES.md) for credits.
