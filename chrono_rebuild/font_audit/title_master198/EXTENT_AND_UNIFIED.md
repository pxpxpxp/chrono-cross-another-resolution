# Unified ellipsis collector and native overlay extent gate

## Tested source-only compaction
`panel_unified.c` adds period shape `(UV0e2c,w3,h3)` to the shared shape table, puts three period Xpositions in the same59-position ordinal sequence, and routes all glyphs through the SAME complete fourcorner/page/CLUT/count checks. This removes the separate period branch without changing acceptance.

Same MIPS-I object compilation yields1153B total versus1404B contiguous prototype:251B saved. Old incomplete56probe896B is still257B smaller. These object totals include ABI overhead and are not a substitute for a retained whole-stage link. Existing824B linked failure remains unresolved; no enlarged linker range or installable build is claimed.

State20B retains base+two completeness masks+bad/ready. Tests: ASan/UBSan59actual packets,18880individual bitmutations,100000random packets, invalid IDs and exact old/new state comparisons. Both retained banks/snapshots still pass59complete, each omission,duplicateperiod/noncontiguousIDs/terminal/epoch failure. See unified_tests.log. No fontbitmap emitted.

## File extent versus live ownership
Native loader evidence from resident800a8a30: selects group9, resolves local file length via80044924, calls fixedallocator8003d070 at800a8a60 with size and desiredaddress from800e21e4; stores resulting pointer800e1504. Files4/5 are separate allocations. Cleanup800a9504 calls8003d504 on800e1504. Thus a genuine root40 logical-size extension would in principle be allocator-owned if allocation succeeds, rather than an arbitrary cave. It is NOT presently feasible at this fixed base for a multi-hundred-byte addition.

Fresh read-only live predecessor-chain audit, rooted at8007ee48 (not scanning stale headers):
- original_cold_cancel_exact: fixed status7 root40 payload801d2800..801f4c10=140304B; next free block header801f4c10, payload5028B, ends801f5fbc.
- module195_continue_open197 and module195_continue_cancel_newgame197: fixed status7 root40 payload801d2800..801f5fa8=145320B; free header801f5fa8, payload12B, ends801f5fbc.
- immediately above: live status1 payload801f5fc4..801f8ee4=12064B; then36B and24800B status1 blocks to801feff8 sentinel. These are not disposable zeros.
- module195_cold and original_cold_native_loaded have no live root40 allocation in that snapshot, but the same high native blocks remain. Do not call these title-allocation proof merely from filenames.

Current title limit801f5fa8 exactly equals the live overlay allocation end. Existing extension5016B consumed almost the entire former free interval. Remaining20addressbytes until the nextheader include the freeblock's8byteheader; actual available extension requires allocator split/rounding proof and cannot supply the824B deficit. Physical71sector root40 extent has88B padding, not runtimeownership; blindly setting logicalpaddingzero would already cross the observed801f5fbc nativeblock boundary. Larger physical extent/TOC changes alone cannot solve that.

## Safe next engineering options / gates
1. Continue true code compaction within current verified bounds; still needs all59text, fullframe/cursor and inherited DRAWENV clip gate, completefallback, X2output capacity.
2. Separate native-owned title code allocation/loader at a verified main-thread safe point, with exactlength/hash/cacheflush, full rollback/quarantine, callback quiescence and release before title_rebuild/nativegroupcleanup. Existing48KiB scratch can hold additional plan state only after explicitly changing and verifying its internal layout; it does not automatically provide executable storage/loading.
3. Relocating root40 base or moving high persistent blocks is a much larger native architecture change, not authorized by current freeextent evidence. Absolute overlay references and lifetime must be audited first; no recommendation to overwrite/free/move those native blocks.

Any future extent approach must retain source/TOC guards, highblock collision checks, allocator-return validation, asyncread completion and error handling, whole title/menu cleanup, Disc1/Disc2 matching native counterparts, and runtime cold/rebuild/cancel/load/field tests. No source guard limits, disc images or emulator/core behavior changed in this audit.
