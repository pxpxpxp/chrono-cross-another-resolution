# R10 · Assigned Elements and a symbol recovery experiment

[Previous checkpoint](PS1_ALLOCATE.md) covered the right list. The left
list has a different quantity renderer. Keep private R10 unchanged. The
[probe](ps1_grid_probe.s) runs only in the [host harness](test_ps1_grid.py).
No build or public assets changed.

## What the archive establishes

[Six fields](ps1-r10-grid.csv) register at their predicted origins in
the original 480i pane at 47 s. The fixture sets the panel at (10,27)
and Tablet at index 6 with five uses. Stock-like R2 templates for
Element, Level, 1 and the assigned Tablet score 0.9176–0.9794. The R5 t
advance moves Tablet one pixel left while preserving the right edge.
Active bounds exclude the right and bottom endpoints. For presentation,
multiply active X by 1.25 and add 8 to Y.

The multiplication sign and 5 each score Dice 1.0 within their quads in
both comparisons. The native masks match the original pane. R10's
projected masks match the **older 0.999e** 240p pane. These are two
different masks. The 5 loses its top and middle bars, retaining 10 of
27 bright pixels. No live R10 or probe capture. Stock mean thresholds
are 112 for the header, 140 on the light name bar and 170 for the
outlined symbols. The older 240p symbol threshold is 180. The test
checks ±2 pixels. It uses the prior page-relative suji interpretation
and rounds the source row to nearest. Confirm actual transfer addresses
and GPU rasterization on a matched dump.

## Experiment and limits

The trace starts at 0x801e162c. It executes the decimal division through
signed MULT and MFHI, level adjustment, placement and reveal loop. The
host supplies inventory, slot mapping, remaining uses, character,
natural level and indexed names. It intercepts the small grid map,
formatting, copying, boxes and graphics SDK. Descriptor-derived FT4s
stand in for SDK output. An actual packet dump is needed to establish
the primitive type. No new title or string centering.

* [Twenty symbols](ps1-r10-grid-shapes.csv) use the native texture.
  With R10 sampling the minus has no bright pixels and the plus loses
  its crossbar. The quantity digits 2, 5 and 9 split into disconnected
  components. The counters change for 0, 4, 8 and 9. The adjustments
  are projections. The small ×1 prefix uses a separate font glyph 96
  and remains unresolved.
* The experiment preserves the full source height of those small symbols
  within each 12-row slot. Only the vertical vertices change. The test
  compares stepped assembly to an independent placement model, checks
  both sampling phases against the source pixels and preserves the Xs,
  UVs, colors, list name commands and level title. On the archived fixture
  the bright 5 spans active Y 150–157, matching the name.
* [242 rows](ps1-r10-grid-rows.csv) cover counts 0–99 and deltas −7 to +7
  across 11 positions, selected and unselected, converter modes 2 and 7.
  Synthetic combinations test geometry regardless of inventory limits.
  Minimum bright separation is one pixel between adjacent symbols and
  one row between entries. Dark outlines can touch. Also checked eleven
  reveal states, ID 238 and fourteen unaffected packets including the
  separate neutral header signs. [Host log](ps1-r10-grid-host.txt).
* All 42 embedded TIM palettes were checked on the pinned R10 pair.
  None covers (512,177). Disabled CLUT 0x2c60 may be generated at runtime.
  No disabled ink inferred.

The harness redirects a CLUT mismatch branch into **196 bytes of virtual
test code**. The address is fictitious. Do not install or stage that
image. The R4 loop has four bytes spare. Before any BPS, establish a
safe placement, verify SDK packets, restrict matching to the actual
grid including transitions and fades, and test clipping and cost.
The present shape and color checks do not prove exclusive ownership.
Clean 934/935/953, both RAM sizes, return stability and hardware remain open.

## Reproduce

Use Python with assertions, NumPy, SciPy, ffmpeg, Node and sharp.
Keep the local JSON and comparison private.

```sh
python test_ps1_grid.py "$R2" "$R9" "$R10" "$VIDEO" "$OUT"
node ps1_grid_chart.cjs "$OUT/private-grid.json" "$OUT/Chrono_Cross_R10_Grid_Trial.png"
```
