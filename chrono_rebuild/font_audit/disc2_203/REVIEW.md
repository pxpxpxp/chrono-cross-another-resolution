# Independent Disc 2 video-path and native-overlay audit

Read-only source audit. No emulator runs, patch creation, disc changes or release actions.

## Revision and scan scope

Verified supplied Disc2 SHA-256 `e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899`.

Scanned315,390 raw sectors:315,386 Mode2 Form1 payloads and four excluded Form2 sectors. Hidden-table interpretation matches the original layout:6,059 entries before the final boundary, with empty aliases retained. Raw pattern tests include sector-boundary carry.

One executable header, one exact original startup sequence, one exact original common GP1 writer and four literal GP1 pointers were found. All belong to the resident executable. No additional LUI1f80 followed within16 instructions by load/store offset1814 using that register was found. This is the same bounded negative result as Disc1, not proof against compressed or computed writers.

## Whole native code-file equivalence

Computed whole logical-file SHA-256 values, respecting sector extents and padding. All fifteen selected code roots are byte-identical to Disc1:

`0, 4, 5, 6, 7, 8, 9, 38, 40, 226, 2054, 2055, 2058, 2538, 2539`.

Root0 therefore independently confirms identical original executable bytes, including startup, writer, active-range builder and VSync behavior. Root38 is the previously runtime-identified naming module; root40 is the party/title menu family; root226 is the runtime-identified shop module. No native menu-code difference was found in these selected files. Roots6/2538 and8/2539 are duplicate pairs on Disc2 as on Disc1. The comparison searched all Disc2 file hashes for exact matches rather than assuming root indices alone.

This does not make a Disc1 patch automatically valid for Disc2. Disc SHA, ISO executable filename, native file table, assets, storage planning and runtime cross-disc lifecycle still require their own guards.

## Mode and active-window path comparison

All34 raw direct SetDefDispEnv80011224 call candidates occur at the same root-relative offsets on both discs. Disc2 has29 raw direct PutDispEnv800127e0 call candidates, matching every Disc1 candidate except the previously unclassified pattern deep in root6054 data. That absent data-pattern candidate is not evidence of a removed executable video path.

The confirmed448 constructors in naming/shop remain identical. The earlier480 constants in roots2054/2058 remain a geometry clue, not a display-mode assertion: inspected constructors actually use224 display height. The resident GP1(07) path remains separate from mode08: NTSC screen.y+16 and screen.h(default240), with native bounds allowing a242-line interval. No07 clamp is recommended. Active content height is not the same as240p sync/output format.

The observed Disc1 RGB24 attract caller's32-byte anchor also occurs once on Disc2. This proves raw code presence, not that Disc2 executes that movie or follows the same boot route.

## Remaining limits and next evidence

- Compressed/encoded code, indirect/computed writers, runtime rewriting and excluded Form2 data remain unclassified.
- No Disc2 runtime, disc swap, late-game menu or ending/credits path was exercised by this audit.
- Identical resident bytes support applying the same semantic review to a separately guarded candidate, but resident identity must still be checked after actual Disc2 boot, save loading, reset and disc transitions.
- Unknown late scenes can still have cropped or incorrectly scaled framebuffer geometry even if every observed mode write is progressive.

Metadata: `results.json`, `overlay_comparison.json`, `path_comparison.json`, `calls.json`, `constructors.json`. Reproducible scripts are adjacent. No game pixels or executable bytes were exported.
