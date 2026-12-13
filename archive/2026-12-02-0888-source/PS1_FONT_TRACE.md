# R15 · Continue still replaces the card font

[Results](ps1-r15-font-checks.txt) · [Trace checks](test_ps1_font_trace.py) · [R15](PS1_HEADINGS.md)

The title overlay replaces letters and digits on both slot choices and both
missing-card messages. Only the ellipsis survives on the selector. At 640 × 240
the E in USE ends at x353 and the first dot starts at x430. That leaves 76
blank columns. Stock ends at x426, leaving three. The measurement uses
green ≥ 40/63 in the native RGB565 frames. R15's first line reaches y185,
immediately above the red pointer. Slot 1 ink begins at y192. The sprite for
the pointer kept its original position while the text moved.

The exact 1,019-pixel mask reconstructed from 766 white GPU rectangles
appears from 16.00 s in the 2 MiB speed edit and 18.63 s in the experimental
8 MiB edit. Both cut away at 20.25 s. The optional check scans both sides of
all 3,000 source frames per edit before scaling and encoding. It detects
this selector at its recorded coordinates, not arbitrary strings.

## Isolation

- PCSX-ReARMed 739260736b4d6ab22921ffd2391762476199c434, HLE,
  interpreter and PEOPS. Stock and R15 US discs 1 and 2 at 2 MiB. The
  expanded memory experiment used R15 Disc 1 only. The two runs reproduced
  all 54 common RGB565 snapshots byte for byte. The repeat added the
  New Game and Continue texture strip checks.
- The glyph texture is still resident. The first 160 rows of the title
  font page match the in-game selector. The title uses page 15 and the
  in-game dialog uses page 10. The latter draws two passes for each of
  the original 59 glyphs with the expected x positions and UV row offset.
- R15 writes 0x60ffffff runs from the store at 0x801f50fc
  (interpreter PC 0x801f5100). In a separate cold boot, the RAM probe
  returns zero instead of calling the replacement routine at 0x801f5668.
  This selects the existing textured path. All 59 selector and 35 error
  glyphs match stock UV rectangles and x positions with halved y edges.
  The probe restores the three-column gap. The title converter still
  uses a single sample pass. Fine strokes need review.
- Disc 1 in-game samples cover Main, two Profiles, Equipment, Elements,
  Allocate, empty Key Items, Customize, Controller, Load and its selector.
  No matching white rectangles appeared in those 15-frame windows.
  R15's gear headings are separate intentional word sprites. This
  does not rule out other font paths or unvisited strings.
- The probe is deliberately broad within the title converter. Scope any
  persistent change to the affected drawing path and check actual card
  data, file selection, valid loads, returns and other title states.
  No BPS change, hardware test, physical card access or speed claim.

## Repeat privately

Use two disposable clean copies of the core at the commit above and an
empty output folder. Set SRC to this source directory, CORE to the core
copy and OUT to the output directory, all absolute. Run the following
once for each core. Use N=2 for stock and N=8 for the expanded experiment.

```sh
cd "$CORE"
if [ "$N" = 8 ]; then
    python3 "$SRC/prepare_font_trace.py" --experimental8
else
    python3 "$SRC/prepare_font_trace.py"
fi
make -j4 -f Makefile.libretro DYNAREC=0 BUILTIN_GPU=peops HAVE_CHD=0 HAVE_PHYSICAL_CDROM=0
g++ -O2 -std=c++17 "$SRC/capture_ps1_font.cpp" -Ideps/libretro-common/include \
  "$CORE/pcsx_rearmed_libretro.so" -Wl,-rpath,"$CORE" -o "$OUT/audit$N"
```

Use absolute CUE paths in A1 and A2 for stock discs and F1 and F2 for
the R15 pair. Keep all trace output private, including the VRAM snapshots.
Each probe starts from the same R15 CUE. A new process discards the probe.

```sh
cd "$OUT"
./audit2 A1 "$A1" title
./audit2 A2 "$A2" title
./audit2 F1 "$F1" title
./audit2 F2 "$F2" title
./audit2 P1 "$F1" probe
./audit2 P2 "$F2" probe
./audit8 F8 "$F1" title
./audit8 P8 "$F1" probe
./audit2 A1 "$A1" game
./audit2 F1 "$F1" game
python3 "$SRC/test_ps1_font_trace.py" trace
```

The checker uses NumPy. Optionally append the private reel input directory
with the original Zstandard streams, TSV indices and ram2/ram8 cut lists
to reproduce the last two lines. That option also needs Python zstandard.
