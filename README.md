# Chrono Cross: Another Resolution

Chrono Cross: Another Resolution redraws the PlayStation game’s interlaced menus in 240p for steadier CRT text and fewer display-mode changes on scalers. This repository also preserves development checkpoints and validation notes. **This repository is not a release.** Experimental Test206 was delivered separately with explicit limitations; final visual parity and whole-game/hardware validation remain open. No game, disc, BIOS, save, RAM, texture, or extracted font data is included. MiSTer Main is not modified.

[Watch the .888 Beta showcase and see what changes in 240p](https://pxpxpxp.github.io/chrono-cross-another-resolution/).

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

## Attribution and scope

See `THIRD_PARTY_NOTICES.md`. Original Chrono Cross game data and artwork remain the property of their respective owners and are absent here. Upstream project authorship is preserved. No upstream pull request, release, ROM image, or hardware-tested claim is implied.
