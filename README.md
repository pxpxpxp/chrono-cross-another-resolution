# Chrono Cross · Another Resolution

**Latest build · R53E** &nbsp; | &nbsp; **MiSTer PSX confirmed** &nbsp; | &nbsp; U.S. Disc 1 + Disc 2 · 2 MB RAM

[Download R53E with the offline installer](https://github.com/pxpxpxp/chrono-cross-another-resolution/releases/download/R53E/Chrono_Cross_Another_Resolution_R53E.zip) · [Release notes](https://github.com/pxpxpxp/chrono-cross-another-resolution/releases/tag/R53E) · [Installation guide](https://pxpxpxp.github.io/chrono-cross-another-resolution/#install) · [SHA-256](docs/Chrono_Cross_Another_Resolution_R53E.zip.sha256)

Another Resolution keeps the menus of *Chrono Cross* in 240p and speeds up menu and room transitions. **R53E fixes the freeze at the end of the Fort Dragonia introduction.** In R53C, the music could keep playing while the game stopped responding, even with no controller input.

The opening passed on MiSTer PSX with the standard CPU, normal CD speed and 2 MB RAM. This confirmation came after packaging, so the original ZIP still lists the hardware check as pending.

## Install or upgrade

1. Back up your saves and extract the kit. Open `Chrono_Cross_Another_Resolution_R53E_Installer.html` locally in a desktop browser. Allow about 5 GB of free space for both discs.
2. Select clean U.S. or R53C single-track MODE2/2352 BINs. Choose **Build patched ZIP**, then **Save R53E.zip** for both discs. You can also build Disc 1 alone to try the opening. The separate BPS and Python options require clean U.S. BINs.
3. Extract the result into a new folder. Cold boot `R53E-D1/R53E-D1.cue` or use `R53E.m3u` on players that support playlists. Start fresh or load an in-game save. A save state from R53C can bring back the freeze.
4. Use R53E on both discs before the story asks you to change discs. Load `R53E-D2.cue` at the prompt.

## What changed in R53E

A background Party menu read could run a misaligned load in a MIPS jump delay slot. R53E moves that load out of the delay slot and separates it from the comparison that uses the result. The patch changes four instructions in sector 228 of each disc. Menu preloading, controller behavior and 5 px Party lettering are unchanged.

Beetle PSX with OpenBIOS reproduced the R53C freeze. R53E passed the intro, idle, movement, first room change, Party and Status checks. PCSX-ReARMed also passed repeated room changes and the Disc 2 New Game prompt followed by loading Disc 1. Original PlayStation hardware, the natural late-game swap and a full playthrough remain unverified.

[Previous build · R53C](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53c.html) · [R53 Fine Line archive](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53-fine-line.html)

## Why 240p?

The original game switches from 240p to 480i when you open Party or Equipment. The alternating lines can make fine lettering shimmer on a CRT. Some scalers briefly lose the picture while they lock onto the new signal.

Another Resolution keeps the converted menus in 240p. Emulator captures show Party and Equipment at 512 × 240, Save / Load at 640 × 240 and the field at 320 × 240. The load times below exclude any delay from the scaler or display.

## R53C comparison footage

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

The six submenu entries took **85% less time** in total. One post-battle blackout lasted longer, rising from 107 to 120 calls. The two runs ended with different rewards. These timings and captures are from R53C. R53E has not been timed separately.

[Explore all 692 R53C measurements](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53c/R53C_vs_PS1.html#chart) · [Compare all six Party commands](https://pxpxpxp.github.io/chrono-cross-another-resolution/r53c/Party_Menu_PS1_Comparison.html)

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

