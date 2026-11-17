# Original utility-source checkpoint

This narrowly reviewed backup contains only two utility source files authored during this project. It contains no ROM/disc/BIOS bytes, extracted assets or fonts, game-derived patches, screenshots, save files, compiled binaries, third-party core code, credentials, or personal runtime data. It is not a complete project backup and does not certify other existing repository content.

## Contents

- `overlay.c`: Linux read virtualization for sparse 2352-byte sector overlays. The overlay payload and source images are deliberately excluded. Compile check: `gcc -shared -fPIC -Wall -Wextra -o overlay.so overlay.c -ldl -pthread`. This is a narrow emulator test helper, NOT a security boundary or general write protection.
- `archive.py`: workspace-specific script for comparing intermediate disc images with a separately retained baseline, writing reversible compressed deltas, comparing reconstruction byte-for-byte, recording SHA-256 manifests, then deleting the intermediate. **Do not execute the archive path casually: it deletes named intermediate files after verification.** It was preserved for audit/recovery and must be reviewed before reuse. `restore` creates a new output and validates hashes. All data deltas/manifests/images are excluded here. Python syntax compilation passed.

Both are historical engineering utilities, not finished public releases. Runtime validation belongs to the corresponding project checkpoints. Baselines, game assets, font artwork, upstream/decompiled source and binary patches stay outside this upload; private visibility is not a substitute for provenance review.
