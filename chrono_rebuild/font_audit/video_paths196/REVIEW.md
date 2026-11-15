# Untested video-path audit after candidate195
Read-only source and retained-RAM study, not a new runtime test or universal coverage claim.

## New bounded evidence
The original resident EXE contains one exact 36-byte generic-writer sequence, at80013c34. All24 retained module195 2MiB snapshots scanned contain no additional exact original writer copy. These snapshots retain dispatchslot80063da8=80013c34, GP1pointer80063ee8=1f801814 and VSyncpointer80069c00=1f801814. Exact-pattern absence does not exclude equivalent writers, computed addresses, compressed/unloaded overlays or later copies. Results and reproducible scan are adjacent.

PutDispEnv entry is800127e0 (not800127b0). Three resident direct callers found:8003f3f8,80040328,800403e4. The latter two use alternating environment structures and VSync immediately before publication. They are useful additional read-only trace sites; their existence alone does not identify them as FMV code. Do not label a function movie playback from surrounding buffer exchange alone.

## Geometry / movie-specific checks
At PutDispEnv entry log the pointed20-byte DISPENV: signed x/y/w/h at+0/+2/+4/+6, screen rectangle+8..14, interlace+16, RGB24+17. Pair this with raw incoming/outgoing GP1(08), display origin05, ranges06/07 and framebuffer uploads. Source12908 sets RGB24bit4 from+17,1291c sets interlacebit5 from+16,1299c addsbits2/5 for height>256(NTSC) or>288(PAL). Guard changes only08bits2/5, not these native fields or framebuffer layout. Thus a movie can stay progressive yet have wrong visible height, packedRGB24 stride, alternating origin, cropped bottom or wrong aspect. Compare actual unmodified movie and patched movie at matched timestamps, including skip and natural completion; retain bit4 and all width/PAL bits. No identified movie entry or movie execution is claimed here.

## Parity behavior
Resident VSync entry800278e4 reads GPUstatus through80069c00. After waiting a VBlank it snapshotsstatus at279a8;279c0..c8 tests bit22 and skips the bit31-change polling loop when progressive. This is hardware-status based, not stale DISPENV.isinter based. Read-only trace points279c8/279d0/27a08 can show whether the loop is entered and exits. The inspected loop is safe by construction when the actual status bit22 is clear, but this says nothing about independent overlay status polls. A stalled transition should record PC, status, pendingGPU/DMA and native callback state instead of assuming interlace-loop failure.

## Prioritized additional checks
1. Parent's genuine NewGame/movie/dream/battle/results path: guard identity, raw mode writes, displayed frame geometry, natural and skipped transitions.
2. Movie/ending or other RGB24 path when legitimately reachable: modebit4 preserved, uploads/stride/05 origins and clipping correct. Do not force scene flags or infer this from menu screenshots.
3. Game over / title return / soft reset / load transitions: resident entry and guard identity rechecked after any executable/overlay reload; capture all08 writers with callsitePC and surrounding instructions.
4. On every newly loaded overlay, scan actual loaded executable spans for direct GP1 writes and status polls, then trace actual traffic. Exact writer-byte scan is only a cheap supplementary check.
5. Disc2 is OUT OF SCOPE currently: supplied folder has only Disc1 BIN/CUE. Do not apply Disc1 offset/signature/CRC rules to Disc2. A second executable or boot/reload could replace both hook and compact startup; must identify that disc's executable SHA, load range, entry, native writer, startup and every cross-disc reload before extending the claim.

No game, emulator, core, shared source or disc edits were made. This report supports further bounded testing, not a whole-game/PVM guarantee.
