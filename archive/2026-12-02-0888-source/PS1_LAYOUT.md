# PS1 Layout R1

This experiment follows the Type 128 checkpoint on a separate branch.
The two builds start from the pinned December 2 .888 Lighter Pixel Font
patches. Both restore the three prior coordinate changes in the recovered
HP, ACC/AGL and M.RES. sectors. Neither applies the Type 128 compact font
or its layout rules. The .888 loader, cache and field changes remain.
The scope is the in-game menu overlay. Title and other overlays can still
look different from a clean US disc.

## 480i

Use this variant to compare against the original PS1 layout. The two
draw and display environments request 512 × 448 again. Twelve call sites
go directly to the original display, draw and ordering-table functions.
The first draw enters the old bootstrap address but now tail-calls the
original submission routine with the incoming list. This avoids installing
the compact hooks. The cached path still calls its own wrapper. Check
[ps1_interlace.py](ps1_interlace.py) for the exact sites.

The [host instruction test](test_interlace.py) checks both sets of
environment parameters. It traces the original-list argument through
the direct entry and the expanded wrapper with five controller inputs.
The graphics SDK calls are stubbed. Actual interlace timing, scanout,
menu return and pixel identity require matched runtime captures.

## 240p

[The packet converter](ps1_layout.s) enters after .888 acquires scratch
space and drains the GPU. It reads native drawing commands, keeps the X
coordinates and texture references, halves signed Y coordinates and
converts textured sprites to quads. It handles compound commands, lines,
clip state and draw offsets. The bank holds 64 KiB including the terminal
tag. The converter rejects malformed lists, unsupported image transfers,
over-budget output and chains longer than 4,096 nodes. Rejection returns
a null list through the existing failure path. Check for missing frames
in particular when opening a submenu or changing equipment. Existing
suspended and allocation-failure paths remain outside the converter.

The overlay configures **512 × 224 active pixels** for 240p. The archived
PS1 references are 640 × 480 presentations. The private mockup uses a
640 × 240 presentation grid with doubled rows for 4:3 viewing. Its left
column is the reference. Its right column samples odd source rows after
removing presentation duplicates. This approximates the resolution loss.
Packet rasterization, primitive edges, texture sampling and field phase
can differ. Thin strokes are most exposed.

## Verification

- [Patch replay](ps1-tests.txt) covers all four BPS files using generated
  sources with the recovered sectors. It checks the CRC difference,
  changed-sector EDC/ECC, direct, cached and staged copies, and the
  decoded overlay and helper modules.
- [Rebuild hashes](ps1-rebuild.txt) match a second build byte for byte.
- [Packet checks](ps1-text.txt) use the extracted overlay and cached text
  banks. The shared 240p renderer retained all 7,004 Equipment and 4,005
  Items commands in the indexed test. No X, UV or palette changes were
  observed in those quads. The 330-quad stress input uses synthetic names.
  It exceeds the Type 128 record limit. Live reachability is unknown.
- [Reference checks](ps1-preview.txt) cover two archived stock images.
  Equipment shows a Recovery value of 10. The two digits have separate
  bright spans at X 242–248 and 251–259 on the 640-wide presentation.
  This confirms a useful two-digit test scene for Type 128 as well.

## Reproduction

Use Python 3 with assertions enabled, system liblz4 and the existing
project modules. The optional private preview uses Node.js and sharp.
The output directory must be new. The Type 128 directory contains the
private standalone BPS pair used only for the stress comparison.

```sh
python build_ps1_layout.py "$LIGHTER1" "$LIGHTER2" out
python test_ps1_layout.py "$LIGHTER1" "$LIGHTER2" out
python test_ps1_text.py "$LIGHTER1" "$LIGHTER2" out "$TYPE128"
node ps1_preview.cjs "$PRIVATE/preview.png"
```

## Live checks still needed

Apply each BPS directly to the matching clean US single-track BIN.
Use a disposable memory card. Cold boot both discs with each RAM setting.
Record native frame dimensions and compare matched scenes against clean
US menus in Main, Status, Equipment, Items, Elements, Profile, Controller,
Customize and memory card. Include Recovery 10, HP, long descriptions,
Status refresh, repeated returns, field re-entry, save/load and disc swap.
No clean BIN application, emulation, hardware run or public release here.
