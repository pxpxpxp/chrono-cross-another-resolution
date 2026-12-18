# Chrono Cross · Another Resolution

**Latest build · R53E** &nbsp; | &nbsp; **MiSTer PSX confirmed** &nbsp; | &nbsp; U.S. Disc 1 + Disc 2 · 2 MB RAM

[Download R53E with the offline installer](https://github.com/pxpxpxp/chrono-cross-another-resolution/releases/download/R53E/Chrono_Cross_Another_Resolution_R53E.zip) · [Release notes](https://github.com/pxpxpxp/chrono-cross-another-resolution/releases/tag/R53E) · [Installation guide](https://pxpxpxp.github.io/chrono-cross-another-resolution/#install) · [SHA-256](docs/Chrono_Cross_Another_Resolution_R53E.zip.sha256)

Another Resolution keeps the menus of *Chrono Cross* in 240p and speeds up menu and room transitions. **R53E fixes the freeze at the end of the Fort Dragonia introduction.** The freeze could happen even without controller input.

The opening passed on MiSTer PSX with the standard CPU, normal CD speed and 2 MB RAM.

## Install R53E

1. Back up your saves and extract the kit. Open `Chrono_Cross_Another_Resolution_R53E_Installer.html` locally in a desktop browser. Allow about 5 GB of free space for both discs.
2. Select clean U.S. single-track MODE2/2352 BINs. Choose **Build patched ZIP**, then **Save R53E.zip** for both discs. You can also build Disc 1 alone to try the opening. The separate BPS and Python options require clean U.S. BINs.
3. Extract the result into a new folder. Cold boot `R53E-D1/R53E-D1.cue` or use `R53E.m3u` on players that support playlists. Start fresh or load an in-game save. Avoid loading save states.
4. Use R53E on both discs before the story asks you to change discs. Load `R53E-D2.cue` at the prompt.

## What changed in R53E

A background Party menu read could run a misaligned load in a MIPS jump delay slot. R53E moves that load out of the delay slot and separates it from the comparison that uses the result. The patch changes four instructions in sector 228 of each disc. Menu preloading, controller behavior and 5 px Party lettering are unchanged.

In Beetle PSX with OpenBIOS, R53E passed the intro, idle, movement, first room change, Party and Status checks. PCSX-ReARMed also passed repeated room changes and the Disc 2 New Game prompt followed by loading Disc 1. Original PlayStation hardware, the natural late-game swap and a full playthrough remain unverified.

## Why 240p?

The original game switches from 240p to 480i when you open Party or Equipment. The alternating lines can make fine lettering shimmer on a CRT. Some scalers briefly lose the picture while they lock onto the new signal.

Another Resolution keeps the converted menus in 240p. Emulator captures show Party and Equipment at 512 × 240, Save / Load at 640 × 240 and the field at 320 × 240. The load times below exclude any delay from the scaler or display.

## Reference footage

[![Patched game and stock PS1](docs/reference/poster-wide.webp)](https://pxpxpxp.github.io/chrono-cross-another-resolution/#showcase)

The reel shows 27 synchronized comparisons from U.S. Disc 1 at normal speed. [See all six Party commands at 0:04](https://pxpxpxp.github.io/chrono-cross-another-resolution/#lettering). Both versions ran in PCSX-ReARMed with 2 MB of RAM. Times count emulator calls, roughly 60 per second, and exclude any delay from a display or scaler.

## Reference timings

| Load | Stock PS1 | Patched |
| --- | ---: | ---: |
| Party with all three portraits | 127 | 8 |
| Status profile | 97 | 9 |
| Return from Status to Party | 80 | 6 |
| Six submenu entries combined | 273 | 41 |
| Six room changes combined | 1,261 | 840 |
| Enter Lizard Rock | 201 | 139 |
| Open Party after battle at Lizard Rock | 97 | 49 |

The six submenu entries took **85% less time** in total. One post-battle blackout lasted longer, rising from 107 to 120 calls. The two runs ended with different rewards. The figures are reference measurements. R53E has no separate benchmark run.

[Explore all 692 measurements](https://pxpxpxp.github.io/chrono-cross-another-resolution/reference/Comparison.html#chart) · [Compare all six Party commands](https://pxpxpxp.github.io/chrono-cross-another-resolution/reference/Party_Menu_PS1_Comparison.html)

## Attribution

This is an unofficial fan project. See [third-party notices](THIRD_PARTY_NOTICES.md) for credits.

