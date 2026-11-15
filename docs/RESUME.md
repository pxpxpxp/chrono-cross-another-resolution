# Resume checklist

1. Read README and identify the intended revision. Current browsable baseline is 192; 186 retains the 9px direction, and 187 is an isolated footer candidate.
2. Verify `SOURCE_MANIFEST.json` before restoring code. The history tarball contains source only and is not an executable build output.
3. Supply legally held, private original Disc 1 and the separately retained private baseline and QA fixtures. The tested original identifies SLUS_010.41; original raw BIN SHA-256 is `01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da`. Do not assume another region, revision, or Disc 2 is compatible.
4. Recover the exact prior baseline and toolchain rather than fabricating them. Current rebuild scripts use baseline-128 SHA-256 `628c4709429b8128006e088b6c9ae889ca050dc9b34c544f9329334c8af45e42`. That is a private intermediate, **not the original game hash**. Prior `party128.elf` is also required by the historical relocation build. Missing inputs must be reported, not bypassed.
5. Obtain external dependencies from their official projects; they are not vendored here. Existing paths such as `/tmp/chrono_zig/ziglang/zig`, `/tmp/chrono_ecc.so`, and private runtime executables need reproducible setup work before a fresh checkout can run.
6. Build helper, main, and storage plan using the chosen revision's scripts. Preserve all guards: Main occupied limit 16,128 bytes; helper allocation 40,960 bytes; owned tail 8,192 bytes; packet budget 77,824 bytes. Check the selected revision's reports for exact occupied size and hashes.
7. Run host tests against private retained original/native graphs. Then perform a fresh cold emulator load and matched original/current menu checks. Test repeated navigation, cancellation, field release, and save/load on disposable media.
8. Distinguish source-rendered typography/goal mockups from genuine emulator captures. Capture actual output at matched 4:3 before visual review. Test original menu behavior, all reachable screens, long values, every character slot, counters, clipping, and native artwork.
9. Hardware/PVM/MiSTer validation remains outstanding. Record core/Main versions and video path without modifying MiSTer Main.
10. Produce only a revision-checked patch after the stated validation/appearance gate; never upload resulting game bytes or QA fixtures.

Historical filenames mentioning a naturally acquired item are not proof of acquisition. Some repeat-region tests use an empty list; inspect actual retained evidence before claiming populated inventory coverage.
