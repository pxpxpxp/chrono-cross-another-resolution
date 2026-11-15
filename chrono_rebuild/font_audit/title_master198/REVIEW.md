# Title / Continue coherent-master path (read-only)

## Actual observation and source cause
Inspected module195_continue_open197.png (640x240): prompt and card choices have very narrow lettering; it is not the approved menu master proportion. Current tools/title/title_font.c emits genuine resident11-row bitmaps at X1, one rect per horizontal row run, and reconstructs reverse runs with native unscaled advances. Colors are doubled from textured modulation to flat-rect RGB. It is not the party helper renderer and does not inherit its approved glyph-local stroke scaling or fixed advances.

At matched4:3, horizontal coordinate density matters: canonical master8/5 at512pixels requires factor2 at640pixels for equal physical proportions (1.6*640/512). Applying8/5 indiscriminately to640 would remain20% physically narrower. Preserve the same native master, uniform glyph-local stroke widths and cumulative fixed advances, not a new condensed alphabet. Vertical9px master remains appropriate for first coherent comparison; smaller roles are a separate user decision.

Actual resident advance metrics from197 RAM (text only, no font pixels exported):
- SELECT A MEMORY CARD SLOT TO USE: X1 advance210; rounded8/5 advance328; X2 advance420.
- MEMORY CARD SLOT 1 / 2: X1 advance122; rounded8/5 advance191; X2 advance244.
Current visible box approximately139..497,358pixels wide. A420px heading cannot fit its original one-line panel, so a per-letter scale substitution is not a safe fix. Choices can fit; prompt needs an explicitly designed wider panel or two lines, coordinated cursor and row spacing. Do not deliver a half-converted prompt/choice screenshot as coherent completion.

## Ownership and exact current budgets
Current title_stage.elf allocated sections: font801f4f10..801f51f1 (737B within768B bound ending5210); text5340..5f88, GOT5f90..5f98, emptyBSS aligned5fa0. Ownedstageend5fa8. Approximately31B font-gap and8B tail margin, alignment-sensitive, not a practical new collector budget. The party helper at8018e208 cannot be called: it is not loaded/owned on first cold title entry and has independent menu lifetime. Native font addresses are resident, so no font duplication is needed.
Title48KiB scratch is single-bank, DrawSync-drained before reuse. Output ends scratch+0x2fe0 words; run cache occupies following words, DRAWENV copy starts+2fe4 and DISPENV+2ffb. No spare multi-KiB tail may be assumed. Keep all these boundaries. release is called before native background reload801d4330 and after title/Continue return; preserve it. The obsolete README describes early two-bank/old versions, not current source.

## Concrete manageable next implementation
First isolate **Continue card-selection panel**, not all title states or Vibration. Build a source-only whole-panel collector from actual original197/current197 OT: exact CLUT/page/UV/dimensions and reconstructed text, complete prompt+twochoices, single draw/clip epoch, unique IDs, bounded glyph count. Keep its complete ready flag separate from general title output. Reject missing/unknown/duplicate fields before any replacement; retain the historical entire panel on failure.
Use canonical master at2xhorizontal for640-wide output, fixed per-glyph advances; reuse full-row vertical rectangle coalescing already proved in party renderer to cut output cost without changing pixels. Lay out the full prompt in a guarded wider panel or split only at a known whole-word boundary. Keep all original words, selection colors and cursor artwork. Derive panel/clip coordinates from actual native packets before choosing geometry; visual bounds above are not sufficient packet guards.
Do not allocate/load a new helper or expand the overlay solely to make it fit. First measure an isolated title renderer refactor and share bounded geometry/glyph emission code while retaining font/tail linker assertions. If this cannot reclaim enough code, report the measured deficit and require a separate ownership design; do not use nearby zeros. Existing bodyrun compression alone may save packet space but is not proven to save code.
Once the panel passes: extend separate exact plans to populated recordlist, empty/error notice, then Vibration. Vibration actual capture/packet identity was not available under the inspected197 filenames, so no blind same-CLUT assumption or promise of shared layout.

## Required source and runtime proof
- Exhaustive master glyph/pair raster equivalence atX2, proper spacing and full native alphabet relevant to accepted runs; all unsupported punctuation falls back.
- Retained original197/current197 packet tests, reversed/forward chains, bad page/dimensions/unknown glyph, missing/duplicate lines, clipped or interleaved epochs, bank edge and canaries; packet counts vsunchanged48KiB.
- Cold first entry, both card slots, empty/populated/error panels, cancel/reenter, load tofield, NewGame/Vibration, title rebuild and native allocation failures. No stale prepared pointers acrossrelease.
- Actual4:3 comparisons with original and canonical master, complete frame review and renderer/guard identity. No emulator test was performed in this audit.
