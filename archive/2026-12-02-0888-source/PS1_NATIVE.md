# R16 · Native menu lettering

[Checks and hashes](ps1-r16-checks.txt) · [Builder](ps1_native.py) · [R15](PS1_HEADINGS.md)

The compact .888 font still appeared in three independent paths. R16 replaces
the observed draws. It retains R15's pre-rendered gear headings, R14 equipment
baselines, green bars, ordinary glyph textures and lowercase t spacing.

- **Continue** now takes the existing textured path at 0x801f5668. Both
  [card slots and empty prompts](PS1_FONT_TRACE.md) retain the stock X and
  UV edges and use halved Y edges. The ellipsis gap is 3 columns again, down
  from 76 in R15. This is a single sample at 640 × 240.
- **Name entry** uses the [overlay's two existing banks](ps1_naming.s) and
  a local copy of the bounded converter. The two grid passes sample adjacent
  native rows. The V=240 cells stop before wrapping into the next page.
  The two omitted rows were transparent in the recorded VRAM. The host
  check caught a branch inside a delay slot in the initial port. The final
  build separates the branches and replays both discs from scratch.
- **Party loading** uses the [normal renderer](ps1_suspended.s) in the
  existing 31,280-byte arena after the GPU drain and scan. The suspended
  states stay limited to 16, 17, 19 and 20. In state 17, the faster draw
  can leave the next darker Elements backdrop on screen. R16 keeps the
  previous background intensity for the 56 matching tiles in that draw.
  The outgoing panel still darkens. The final clear remains. The
  [unrestricted probe](PS1_TRANSITIONS.md) added black frames.

## Measured scope

Both standalone US patches rebuilt identically. Two readers checked output
hashes, and the on-disk BIN hashes matched. Both RAM configurations reached
the title and empty-card prompts on each disc. Disc 1 used the instrumented
PCSX-ReARMed interpreter with HLE and PEOPS. The 8 MiB mapping is experimental.

| Disc 1 transition | Fully black frames in R15 | R16 | R16 old white runs |
| --- | ---: | ---: | ---: |
| Status | 0 | 0 | 0 |
| Equipment | 1 | 1 | 0 |
| Elements → Use | 2 | 2 | 0 |
| Elements → Allocate | 4 | 4 | 0 |

Each row covers 128 scanouts in each RAM configuration. Counts agreed
between configurations. Equal counts do not imply equal timing. The US
party member, animation and clock can vary between boots. Two continuous
runs each visited Kid's Status and returned to the field six times, then
reopened Main. The R15 control emitted 42,684 GP0 0x60ffffff draws. R16
emitted none in either continuous run. A separate 2 MiB replay covers
Profile, Equipment, Load and its selector, Elements, Allocate, empty Key
Items, Customize and Controller, including the paths between samples.

All 62 alphanumeric keys were visible in 15 name-entry frames per mode.
At 512 × 240 the capital M and lowercase m have 28 and 23 pixels above
the green threshold respectively. This checks ink and UV placement, not
legibility of every character in every context. Fine strokes can still
look different at 240p. Untested cases include full inventories, populated
cards and writing, Disc 2 gameplay, disc changes, MiSTer and PS1 hardware.
Keep R15 as a fallback. No release change.

## Reproduction

Use clean US MODE2/2352 inputs and the private R15 patches. Never stack
patches. Keep generated media and traces private.

```sh
python3 "$SRC/ps1_native.py" r15 "$DISC1" "$DISC2" r16
python3 "$SRC/test_ps1_native.py" r15 r16 "$DISC1" "$DISC2"
python3 "$SRC/package_ps1_native.py" r16 Chrono_Cross_PS1_Layout_240p_R16_Both_Discs.zip
```

Use [the two trace cores](PS1_FONT_TRACE.md) and the
[transition harness](PS1_TRANSITIONS.md). Build capture_ps1_native.cpp
with the same include, shared library and rpath flags as the other two
harnesses, naming the executables sweep2 and sweep8. Use a fresh Linux
directory with absolute CUE paths in H1 and H2 for R16, F1 for R15.
The older transition harness uses F for the unmodified input run even
when the CUE points to R16. The old and new output directories must differ.
TITLE and PRIOR refer to the earlier title and transition trace directories.

```sh
./audit2 H1 "$H1" title
./audit2 H2 "$H2" title
./audit8 H8 "$H1" title
./audit8 H9 "$H2" title
./audit2 H1 "$H1" game
for n in 2 8; do
  for route in reel use allocate; do
    ./capture$n F$n "$H1" "$route"
  done
  ./sweep$n H$n "$H1"
done
./sweep2 B2 "$H1"
mkdir control
(cd control && ../sweep2 H2 "$F1")
python3 "$SRC/test_ps1_live_native.py" "$TITLE" "$PRIOR" trace control/H2.counts
```
