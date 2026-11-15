# Read-only GPU range diagnostic proposal

Source-only patch, NOT applied or built. Apply only to a separately copied research core after parent authorization; preserve the current core binary and its hash. The source manifest pins the exact original gpu.c and candidate source hashes. Do not apply to another source revision without review.

Opt-in: set CC_VIDEO_RANGE_TRACE (presence enables, so unset entirely to disable). Logs raw commands00(reset),05(display origin),07(vertical range),08(display mode), before optional CC_TRANSFORM or duplicate-command elision. Each record includes GPU frame counter, PC, RA, previous05/07/08 registers and previous GPU status. It changes no command, register, RAM or video value. fprintf/getenv can affect host performance, so it is a diagnostic core, not release evidence for timing equivalence. No new guest memory reads are introduced.

frame is the GPU frontend frame counter (or0 before initialization), not necessarily the baseline harness's frame numbering. Multiple writes perframe and repeated identical commands are expected. Previous registers describe state before this write. Reset and savestate initialization must be identified separately using PC/context; don't count BIOS/core setup as gameplay.

Decode07: start=raw&1023, end=(raw>>10)&1023, span=end-start. Preserve negative/reversed ranges as anomalies instead of silently wrapping/clamping. Decode05: x=raw&1023, y=(raw>>10)&511. Decode08 separately for RGB24, horizontal resolution, PAL and interlace/vertical-resolution bits. Report actualvaluechanges as well as writecounts. Do not infer visible height solely from07: frontend cropping, framebuffer organization and video mode also matter.

Recommended bounded run: cold boot/attract then existing representative menu and normal reset paths, with CC_TRANSFORM unset. Compare final pixels and guarded-code identities against the unchanged diagnostic baseline. Trace first, decide whether any legitimate overscan range needs attention later. No automatic07 clamp is proposed.
