# Chrono Cross · Another Resolution

**Another Resolution** is a fan patch for both U.S. PlayStation discs of *Chrono Cross*. It redraws menus in native 240p and shortens the wait for menus and room changes. R53C is a 2 MB test release with new 5 px Party lettering based on the original menu.

[Download the two-disc kit](https://pxpxpxp.github.io/chrono-cross-another-resolution/#builds) · [Watch the reel](https://pxpxpxp.github.io/chrono-cross-another-resolution/#showcase) · [Explore all 692 measurements](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53c/R53C_vs_PS1.html#chart)

## Why 240p?

The original game switches from 240p to 480i when you open Party or Equipment. The alternating lines can make fine lettering shimmer on a CRT. Some scalers briefly lose the picture while they lock onto the new signal.

Another Resolution keeps the converted menus in 240p. Emulator captures show Party and Equipment at 512 × 240, Save / Load at 640 × 240 and the field at 320 × 240. The load times below exclude any delay from the scaler or display.

## Two-minute comparison

[![R53C and stock PS1](docs/r53c/poster-r53c-wide.webp)](https://pxpxpxp.github.io/chrono-cross-another-resolution/#showcase)

The reel shows 27 synchronized comparisons from U.S. Disc 1 at normal speed. [See all six Party commands at 0:04](https://pxpxpxp.github.io/chrono-cross-another-resolution/#lettering). Both versions ran in PCSX-ReARMed with 2 MB of RAM. Times count emulator calls, roughly 60 per second, and exclude any delay from a display or scaler.

## Stock PS1 vs. R53C

| Load | Stock PS1 | R53C |
| --- | ---: | ---: |
| Party with all three portraits | 127 | 8 |
| Status profile | 97 | 9 |
| Return from Status to Party | 80 | 6 |
| Six submenu entries combined | 273 | 41 |
| Six room changes combined | 1,261 | 840 |
| Enter Lizard Rock | 201 | 139 |
| Open Party after battle at Lizard Rock | 97 | 49 |

The six submenu entries took **85% less time** in total. One post-battle blackout lasted longer, rising from 107 to 120 calls. The two runs ended with different rewards. The natural late-game disc swap, original PlayStation hardware and MiSTer remain unverified.

## Install both discs

The [R53C ZIP](https://pxpxpxp.github.io/chrono-cross-another-resolution/#builds) includes an offline HTML installer, BPS patches and Python installers. [Check the ZIP checksum](docs/Chrono_Cross_Another_Resolution_R53C.zip.sha256) and back up your saves.

1. Extract the kit, then open `Chrono_Cross_Another_Resolution_R53C_Installer.html` locally in a desktop browser. Allow about 5 GB of free space for both discs.
2. Select your clean U.S. single-track MODE2/2352 BIN files. Click **Build patched ZIP** and then **Save R53C.zip**. Both files stay on your computer.
3. Extract the new `R53C.zip` into a separate folder. Keep the two disc folders beside `R53C.m3u` and open the playlist or `R53C-D1/R53C-D1.cue` with 2 MB of RAM. Start fresh or load an in-game save.

The [install guide](https://pxpxpxp.github.io/chrono-cross-another-resolution/#install) also covers the BPS and Python options.

[Compare all six commands](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53c/Party_Menu_PS1_Comparison.html) · [Previous build · R53 Fine Line](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53-fine-line.html)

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

