# High-vertical geometry candidates and GP1 vertical range
Read-only supplied Disc 1 audit. No new patch, clamp, emulator run or geometry conversion.

## Confirmed independent vertical-range path
Resident PutDispEnv uses DISPENV.screen.y at offset0x0a and screen.h at0x0e for GP1(07), independently of display rectangle height at+6 and interlace byte+16.
At80012a4c..80012a6c, NTSC start=screen.y+16; end=start+(screen.h if nonzero, otherwise240). The later NTSC branch clamps start to16..257 and end to at least start+2 and at most258. It can therefore represent a242-line interval (start16,end258). GP1(07) is assembled at12c7c..12ca4, through the common writer.
The195 guard correctly leaves this command unchanged. Consequently progressive mode does not imply exactly240 active lines. Blindly forcing the range to240 could alter intended overscan, centering or clipping. Capture actual07 start/end alongside08 mode and display/upload geometry before any decision. PAL uses distinct bounds; do not apply NTSC assumptions to it.

## Raw-code scan
Across Form1 payloads, found30 aligned direct JAL patterns to PutDispEnv800127e0 and34 to SetDefDispEnv80011224. Indirect calls, compressed code and constructed targets remain outside this scan. Nearby constants are candidate clues, not proof of arguments. One PutDispEnv match deep in root6054 is particularly unclassified and must not be labeled code from the pattern alone.

Manual inspection establishes real constructor sequences:
- Root38 offsets0x130/0x158/0x18c: constant448 passed as fifth argument to both draw/display environment constructors, width512. Later screen rectangle values include256wide,216high and Y10. Thus framebuffer height448 and active scan interval216 differ intentionally.
- Root226 offsets0x3c/0x64/0x98: equivalent width512,height448 constructor sequence. Two more direct constructor pairs occur at root offsets1148/1200 and2196/2248. Their actual scene identity and coverage must be resolved against loader/runtime evidence before calling them credits or late UI.
- Root40 contains many expected448 environment paths, consistent with the previously converted party/menu family. The scan does not independently prove every subpath was visited.

Important false-positive correction: roots2054 and2058 contain literal480 stored into rectangle-like structures, but their inspected initialization actually passes224 as display height with width640. The480 rectangles are not evidence of a480 display mode. Their helper calls/clip or image role need separate classification. Do not prioritize a speculative480 conversion based on those constants alone.

## Actionable next evidence
Map root38 and root226 to actual loader IDs and scenes, then compare whether the existing menu converters cover those exact constructors. Record the original DISPENV20bytes and copied/converted values at each newly reached path, including source display height, screen height, isinter and RGB24. Unknown448 paths need full draw geometry, clip and upload audit even if195 guarantees the observed mode bits stay clear. No credits identity was established here.

Files: calls.json and constructors.json record bounded direct-call candidates; producer_candidates.json records deliberately broad constant/store candidates; scan.py, constructors.py and producers.py reproduce the metadata. None contains game pixels or executable bytes.
