# R15 · The party font changes during loading

[Replay](capture_ps1_transitions.cpp) · [Checks](test_ps1_transitions.py) · [Results](ps1-r15-transitions.txt)

The [prior check](PS1_FONT_TRACE.md) sampled settled menus. It missed
the outgoing party screen between confirming a character and drawing the
next screen. The title card issue is separate. Keep R15 unchanged.

| Entry | First appearance in 60 Hz speed edits | Bright frames at 2 MiB | Bright frames at experimental 8 MiB |
| --- | --- | ---: | ---: |
| Status | 21.783 s, frame 1307 | 39 | 61 |
| Equipment | 30.850 s, frame 1851 | 8 | 8 |
| Elements → Use | Separate boot | 4 | 3 |
| New Game → name grid | Outside cut | All 15 sampled | All 15 sampled |

Frames start at zero. Counts include repeated scanouts, exclude dim and
black passes and are not load times. Status has a single dark interruption
before the last bright frame. The replay reproduced 128 consecutive pairs
from each of the Status and Equipment cuts on both edits, including the
original side. The cuts use separate New Game boots. Time and the third
party member can vary between the two builds.

The suspended draw issues white rectangles instead of the ordinary
textured lettering. Emulator write logs report PC 0x80191658 on this
path. Reconstructing the white rectangles matches the heading, three
cards, commands and clock/currency. The selected command is amber.
The Allocate control did not emit this white pattern. Name entry has
a distinct writer (observed PC 0x801d81b0), covering the alphabet,
digits, name and prompts. These PC values are what the interpreter
reported on stores. No broad claim about all unvisited menus.

## Temporary probe and rejection

On P runs only, the harness redirects the suspended list after the scan
at 0x8018a5a8 to the installed R15 renderer at 0x8018aa00 for ten emulator
steps around X. Its output stays within the existing 0x80194200 to
0x8019bc30 exclusive limit. The test restores the instructions and does
not modify a disc. It is a diagnostic, unsuitable as a general patch.

- The switch disappears. The Status and Equipment target frames match R15
  byte for byte from the end of each transition through the rest of the
  sample. Black frames stay at zero and one respectively.
- **Reject the broad redirect.** Use goes from two fully black frames to
  nine at 2 MiB and 32 at 8 MiB. Preserve the fade and outgoing buffer
  lifetime before adopting a change. The probe deliberately leaves name
  entry and the title card unchanged.

## Repeat

Use the two instrumented [PCSX-ReARMed trees](PS1_FONT_TRACE.md) and
a fresh private output directory. Run the build line in each tree with
N set to 2 or 8. Use clean US Disc 1 in A1 and its R15 result in F1.
Here the numeric suffix on the capture ID denotes RAM size. Keep VRAM,
clips, and draw logs private.

```sh
g++ -O2 -std=c++17 "$SRC/capture_ps1_transitions.cpp" -I"$CORE/deps/libretro-common/include" \
  "$CORE/pcsx_rearmed_libretro.so" -Wl,-rpath,"$CORE" -o "$OUT/capture$N"
cd "$OUT"
for route in reel use; do
  ./capture2 A2 "$A1" "$route"
  for n in 2 8; do
    ./capture$n F$n "$F1" "$route"
    ./capture$n P$n "$F1" "$route"
  done
done
./capture2 F2 "$F1" allocate
./capture8 F8 "$F1" allocate
python3 "$SRC/test_ps1_transitions.py" trace
```

Append the private speed edit source directory as the second argument
for the optional frame comparisons. Requires NumPy and, for those
comparisons, zstandard. HLE interpreter, PEOPS, US Disc 1 only. No
hardware tests, Disc 2 gameplay or full return stress test in this pass.
