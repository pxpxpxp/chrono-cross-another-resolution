# Standard libretro disk-swap diagnostic frontend

Separate source copy of baseline.c including existing opt-in disposable card import/export. Original baseline and emulator/core are unchanged. Not a game patch and not hardware validation. No emulator was run during construction.

Build/provenance: `provenance.json`. Binary: `chrono_private/baseline_disk_swap205`.

## Launch (parent owns exclusive emulator access)

From workspace root, with `/tmp/chrono_runtime` available and existing load controls:

```sh
CC_TEST_MEMCARD1=1 \
CC_TEST_CARD_IN="$DISPOSABLE_QA_CARD" \
CC_SWAP_PATH="$DISC1_CUE" CC_SWAP_FRAME=8000 \
CC_INPUT_STOP=14000 CC_CAPTURE_EVERY=300 \
chrono_private/baseline_disk_swap205 "$CORE" "$DISC2_CUE" 14001 -1 -1 "$LOAD_CONTROLS" \
  > chrono_private/disc_swap205.log 2>&1
```

Frame 8000 is an example, not verified request timing. Choose a frame AFTER the independently observed native PLEASE INSERT DISC 1 request (existing 6501/7501 control routes). Use actual existing paths. Both initial and replacement cues should resolve to the intended revision; pin their hashes separately. Run original Disc2→original Disc1 first if desired, then 204→195. Do not reuse shared runtime outputs concurrently.

At F: query count/current index; reject zero count, index outside count, already-open lid, missing callbacks. Eject and verify.
At F+1: require lid still open and count unchanged; replace current slot; explicitly select same index; verify index/count/open state.
At F+60: close and verify. The one-second frame dwell exposes an open-lid interval to the game. Core `disk_set_eject_state(false)` separately sets `SetCdOpenCaseTime(time(NULL)+2)`: fast frontend execution is not guaranteed to consume two wall-clock seconds. Allow sufficient runtime and observe native recovery rather than interpreting callback success as load success.

Successful steps log `DISKSWAP` frame, operation, index/count/path. Any failure returns 60..70 and stops; a failed replacement is not automatically closed/retried, since the core may already have modified its internal disk entry. These callbacks have no general transactional rollback contract. Paths remain valid for process lifetime. No add-image or content reload/reset is used.

Both env values must be supplied together; frame must be nonnegative and close must occur before final frame; replacement must be readable nonempty regular file. No swap vars means no swap. Standard disk-control version 0 is deliberately requested, supported by this core at libretro.c:3994..3998. Required function pointers validated on registration. Extended interface unnecessary.

Cold-only diagnostic rejects CC_LOAD_STATE, CC_GAMEHOOK, CC_RAM_FIXTURE. Existing baseline read-only RAM capture and disposable memory-card API remain, no guest hook/fixture path can execute. No card output unless CC_TEST_CARD_OUT provided; output remains exclusive new-file creation. Input card is read-only. Other baseline options/input handling unchanged.

## Validation

`test_swap.c` uses synthetic callbacks only: success ordering, missing interface, invalid index/count, already ejected, eject/replace/index/close failures, changed count, missing vars, invalid/beyond-run frame and absent path. ASan/UBSan pass in `tests.log`. This proves frontend control sequencing/error handling, NOT core disk reload, native request detection, successful game load, or progressive output during swap. Those require the parent's controlled runtime, screenshots, video logs and post-swap guard/module identity checks.
