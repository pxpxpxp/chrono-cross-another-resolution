# Original PS1 US and R21 menu text

The [R21 slot fix](PS1_CARD_R21.md) opens the private 60-second comparison.
The final chapter shows the independent in-game selector. Use Disc 1,
2 MiB, the same PCSX-ReARMed interpreter with HLE and PEOPS on both sides.
The stock source has 480 rows and R21 has 240. Both selectors are 640 pixels
wide, other views are 512. Full frames use a 4:3 presentation. Each detail
uses the same screen coordinates and nearest-neighbor enlargement on both
sides, with twice the source rows for the original.

The [recorder](capture_ps1_reel21.cpp) cold boots each mode, samples every
second emulator step and restores only its own snapshots between routes.
Inputs match. The independent runs can be at different points in animations.
Two Key Items views use temporary inventory flags in both processes. No save
data is required. The separate Elements overview is omitted from the edit.
This comparison tests text presentation. For timings and 8 MiB checks see
the R21 results above.

## Reproduce privately

Build against the normal 2 MiB core with assertions enabled. Use absolute
paths to the clean and patched CUEs. Keep all inputs, outputs and recordings
outside the repository. The [editor](reel_ps1_21.py) uses Python 3, NumPy,
Pillow, FFmpeg with libx264 and ffprobe. Set REEL_FONTS to a TrueType root
with artifacts/dm-sans, artifacts/space-grotesk and dejavu.

```sh
src=$PWD
mkdir -p "$WORK/footage"
g++ -std=c++17 -O2 -I"$CORE/deps/libretro-common/include" \
  capture_ps1_reel21.cpp "$CORE/pcsx_rearmed_libretro.so" -o "$WORK/record"
cd "$WORK/footage"
for mode in title game
do
  ../record A1 "$CLEAN_CUE" "$mode"
  ../record R21 "$R21_CUE" "$mode"
done
python "$src/reel_ps1_21.py" encode "$PWD" "$WORK/reel.mp4"
python "$src/reel_ps1_21.py" verify "$PWD" "$WORK/reel.mp4"
```

The delivered encode had 15 chapters, 1,800 decoded frames, 1920×1080 at
30 fps. Frames 35 and 104 in each chapter were checked against each full
panel and its own crop. All 120 regions passed, with the highest mean
absolute RGB error of 2.729/255 after compression. Local font and encoder
versions may change the bitstream.
