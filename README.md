# Chrono Cross · Another Resolution

**Another Resolution** is a fan patch for the U.S. PlayStation release of *Chrono Cross*. It keeps the picture in 240p when you open a menu and speeds up menu and room transitions. The download covers both discs.

[Download the patch and offline installer](https://github.com/pxpxpxp/chrono-cross-another-resolution/releases/download/R53E/Chrono_Cross_Another_Resolution_R53E.zip) · [Watch the one-minute comparison](https://pxpxpxp.github.io/chrono-cross-another-resolution/#showcase) · [Installation guide](https://pxpxpxp.github.io/chrono-cross-another-resolution/#install) · [SHA-256](docs/Chrono_Cross_Another_Resolution_R53E.zip.sha256)

## Why 240p?

The original game switches from 240p to 480i when you open Party or Equipment. Fine lettering can shimmer on a CRT, and some scalers briefly blank the picture while they adjust to the new signal.

The patch redraws the menus at 240p. You can move from the field to a character’s stats and back without changing video modes.

## How much faster is it?

[![Watch the original and patched game side by side](docs/film/wide.webp)](https://pxpxpxp.github.io/chrono-cross-another-resolution/#showcase)

In the side-by-side comparison, opening six submenus took **41 frames combined**, down from 273. That’s about 3.9 seconds saved across six selections. The one-minute movie shows 12 comparisons at normal speed. [Select a timing](https://pxpxpxp.github.io/chrono-cross-another-resolution/#compare) to see any of the 27 examples in the full reel.

| Load | Stock PS1 | Patched |
| --- | ---: | ---: |
| Party with all three portraits | 127 | 8 |
| Status profile | 97 | 9 |
| Return from Status to Party | 80 | 6 |
| Six submenu entries combined | 273 | 41 |
| Six room changes combined | 1,261 | 840 |
| Enter Lizard Rock | 201 | 139 |
| Open Party after battle at Lizard Rock | 97 | 49 |

These reference timings come from U.S. Disc 1 in PCSX-ReARMed with 2 MB of RAM. Each frame represents one emulator call, roughly 60 per second. The measurements exclude display and scaler delays. Timing varies by scene and when you press the button. A Party reopen after Status took 8 frames in the filmed example with a 30-frame interval. Reopening 10 frames after returning to the field in a separate post-battle test took 94–97 frames across 47 attempts.

[Explore all 692 measurements](https://pxpxpxp.github.io/chrono-cross-another-resolution/reference/Comparison.html#chart) · [Compare the six Party commands](https://pxpxpxp.github.io/chrono-cross-another-resolution/reference/Party_Menu_PS1_Comparison.html)

## How to play

You’ll need your own U.S. Disc 1 and Disc 2 BIN files (single-track MODE2/2352) and about 5 GB of free space. Back up your saves before you start.

1. Extract the download. Open `Chrono_Cross_Another_Resolution_R53E_Installer.html` in a desktop browser. Your files stay on your computer.
2. Select both BIN files. Choose **Build patched ZIP**, then **Save R53E.zip**. You can also patch one disc at a time.
3. Extract the result into a new folder. Keep each BIN beside its CUE file. Open `R53E-D1/R53E-D1.cue` and start a new game or load an in-game save. Load `R53E-D2.cue` when prompted. Players with playlist support can open `R53E.m3u`.

On MiSTer PSX, use the standard CPU setting, normal CD speed and 2 MB of RAM.

The ZIP also includes BPS patches and Python installers. The [installation guide](https://pxpxpxp.github.io/chrono-cross-another-resolution/#install) covers those options.

This is an unofficial fan project. Supply your own game and BIOS. See [third-party notices](THIRD_PARTY_NOTICES.md) for credits.
