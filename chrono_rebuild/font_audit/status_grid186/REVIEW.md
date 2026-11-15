# Native Status grid restoration186 (isolated)

Diagnosis is packet collapse, not loss. Both original128 and patched185 native OT buffers contain exactly3 sprites: x173/177/181,y60,5×3, CLUT36f6 UVb0f0 page0d op64/n4. Patched185 owned output contains all3 at801b3734/375c/3784 as FT4 with vertexY30..31 but unchanged3-row texture. Generic half-height resampling reduces actual artwork to1outputrow; missing visual grid is consistent with that collapse.

Proposed restore uses same source texture at full5×3: copiedY29..32, X unchanged. Native sourcecenter61.5/2=30.75; targetcenter30.5 differs only0.25px, preserving vertical location better than arbitrary shift. Display offset10 givesrows39..41, inside original framed grid31..46. No invented glyph/art or texture mutation.

Header requires mode1, completechain, frame-ready, exact3mask, sameepoch, nativepacket identities and op/count/page/CLUT/UV/dimensions. Copiedpacket must match exact9word transformed shape includingUVcorners; no-op on repeated/already-restored geometry. Other masks/layouts fallback. Caller must initialize everyframe and integrate only after appropriate Status wholeframe readiness; no Main reuse assumption.

ASan/UBSan actual original128/185 bothroots pass:4graphs, exact copied cc_packet output, fulltexture/X/color preservation, bounds/canaries, allmask/mode/incomplete/frame gates, duplicates and bitwisemalformed packets inserted into otherwisecompletegraph. Only RGB mutations remain valid intentionally. No emulator/runtime changes. Actual green visibility, clip and lifecycle confirmation remain parent gates.

## Integrated186 and actual capture
Full-tail UBSan current186: both185 native roots active4/gridready1; exact3cells restored through real helper_border, repeated calls unchanged; all52frames, canonical text/HP and malformed chain/Profile wholefallback still pass. Corrupt gridUV disables grid restoration, retains ordinary native packet fallback; no fabricated grid. Hosttail9432 allocated as sizeof+canaries; target static guard retained.

Actual186 postshop Status versus185:35 changed pixels ONLY x173..185,y39..41, whole remainder byte-identical. Turquoise native row now visible. This is genuine runtime artwork restoration, not a generated image.

## Footer next bounded plan
Actual Status footer matches existing lm_plan exact native fields; isolated test_footer.c reuses current lower_main.h without Main six-underlines requirement. Original Time000:34:52→master inkx30..174,y183 baseline;0/0x46,y195;40Gx177,rightink211,y195.1616 emitted bytes for text subset, not fullgraph. Actual masks fixed7ff,clock7f,coins3,stars1/1. Source malformedUV/page/color/epoch/duplicate and90currency width cases pass.

Native button icons retained: L1 UV4260 CLUT35b6 page6c FT4 x222,y37627×13; R1 UV4296 x454 same dimensions. Canonical clock maximum ink end175 for all digitwidth variants,47px clear of L1. No icon movement needed. Star remains native and can use existing exact+2Y placement. Profileframe ends190display; proposed clockink begins194, remains separate. Currency/star row ends214display within visible224.

Integration proposal (not implemented): collect/finish complete lm footer in Status mode1 with traversed and active4; return bit8 onlyready. Main G/slash emit guard changes !mode→mode<2; add !mode to Main ng_move call to avoid stale/Main-only grid handling whenStatus bit8 set. Existing title bit16 and both cc_xy readiness consumers already scopeMain, so unaffected. Helper lm_place and star movement may scope modes0/1, but lm_line_move remains Main-only. No sixMainunderlines gate forStatus. Every missing/unknown footer field retains whole historical fallback. Main has48bytes margin, so guarded production size and actualwholegraph budget must be measured.
