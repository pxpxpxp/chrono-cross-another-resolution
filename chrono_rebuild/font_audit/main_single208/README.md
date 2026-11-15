# Main single-member reflow208 — SOURCE-ONLY PROTOTYPE

Inspected actual Main_GoalComparison194 pixels and actual native/helper192 paths. The mockup is a composite, not implemented geometry. This prototype moves a **complete single-member card only** to a spacious native-frame two-column stat layout. It does not cover two/three-party redesign. It uses existing actual data, native frame tiles, mini-grid, HP slash and innate icon; no opaque screenshot/background replacement or bitmap copied.

## Proposed layout
512x240 coordinates: native frame envelope250..506,21..116. Name baseline24 using9pxmaster role8; HP/INNATE baseline44 and stat rows63/80/97 using corrected8px role14. Fields ordered STR/ACC, MAG/RES, AGL/M.RES. Per-field labels and actual1..3 digits are measured with authentic master metrics,5px ink gap; column budget114. Header mini-grid retains native artwork and original short gridframe vertical geometry. Full frame tiling is widened/stretched, not an unrelated rectangle. Native bottom/side/frame/underline moves together. Lower menu/portrait/selection remain untouched.

## Contract and ownership
`single.h` exports pure `ms_prepare`, `ms_text`, `ms_frame`, `ms_art`; no allocations or RAM reads. `ms_prepare` requires previously verified complete mc/wc/ng plans, exact single ready mask1, complete frame masks, known grid masks, shared epoch and explicit proven transformed DRAWENV clip/zerooffset. Masks3/7 never enable it. Parent must continue legacy multi-party path unchanged.

**The `clip.proven` flag is a caller obligation, NOT discovered proof.** Actual tests supply a clearly labeled synthetic full-screen clip. Current production must derive/validate inherited environment and draw offsets before enabling this. A matching packet chain alone does not prove clipping. This is a remaining integration blocker.

State152bytes fits within current host shared_type336bytes, potentially as a new mutually-exclusive Main union member. That is a layout proposal only; verify target static_assert and reset/lifetime before integration. Never place it in unowned tail bytes. Whole helper cap40960 and tail cap remain unchanged.

Call text mapper BEFORE legacy mc_text; use corrected8px metric and renderer consistently. Call frame/art mappers on ordinary cc_packet output BEFORE legacy wc/hp/ng moves. A registered token with unexpected converted output returns -1: abort/discard the ENTIRE proposed staged frame. Do not fall back per packet or publish partially transformed text/frame. Existing source-only prototype does not implement this output transaction/preflight; parent must integrate it safely. `helper.c` defines macro `stats`; undef it before including this header, then restore macro if needed.

## Tests performed
- ASan/UBSan synthetic placement/frame test: all36frame tiles, coordinate-only changes, output/state canaries, each36missing masks, unproven/tight/offset clip, incomplete graph, multi-party rejection, cross-epoch rejection.
- Actual two-buffer Main plans from module195_postshop_main.ram and disc2_candidate_swapmenus205.ram. Existing authentic `helper_prepare`/profile parser accepted single member. Both buffers: all36registered native frame packets and3grid+slash/icon packets transformed by **real cc_packet**, then accepted by new mappers. Native UV/color/page preserved. Unused upper UV words contain allocator values and are correctly not interpreted as texturecoordinates.
- Actual master renderer generated each actual stat label/digit at proposed role14 locations; bounds/canaries passed. Duplicate native frame registration fails existing collector. Actual tests use synthetic clip and are not runtime rendering proof.
- No emulator, no patched disc, no production file edit. Only isolated source/prototype objects and logs.

## Budget / unresolved gates
Retained MIPS exports object totals5241bytes (including object overhead/shared tables), not a linked incremental delta. Current helper logical38728 leaves2232bytes to40960. This standalone prototype therefore **does not establish fit**. Integrated sharing/compaction and unchanged strict linker/manifest bounds must succeed before installation; no cap relaxation authorized.

Remaining: actual inherited DRAWENV proof; atomic whole-frame fallback; full output packet-capacity/raster baseline/name/HP verification; complete malformed source graph tests at production boundary; target helper layout/link sizing; actual PVM4:3 visual review; native lifecycle/multi-party regression. Do not treat prototype or host bounds as parity. No source-rendered mockup is claimed as game output.
