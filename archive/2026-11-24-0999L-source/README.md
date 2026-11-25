# 0.999L experimental speed test

**Not a release or a gameplay-validated build.** This is a source-only checkpoint for reproducing the two standalone US patches that were packaged separately. Keep **0.999k** as the normal-play fallback.

0.999L changes four values: arrival input delay 4 → 2 ticks, arrival fade 8 → 4, cached-room exit fade 8 → 4, and minimum aligned bulk copy size 32 → 16 bytes. It does not change typography or native readiness/fallback behavior. Configured durations are not measured load times.

## Rebuild the two test patches

With Python 3 and the two exact standalone 0.999k BPS files, run:

```sh
python3 rebuild.py /path/to/0999k_Disc1.bps /path/to/0999k_Disc2.bps ./0999L-output
```

Use a new output directory. The script verifies the SHA-256 of each input and output, leaves the 0.999k files intact, and builds both byte-identical 0.999L BPS files. It does not require disc images to compose the patch files. **Apply the resulting BPS files to your matching clean US single-track MODE2/2352 BINs, not to 0.999k-patched BINs.** No game or BIOS images, extracted assets, save data, or binary patches are stored in this checkpoint.

| Disc | Clean BIN SHA-256 | 0.999L BPS SHA-256 |
| --- | --- | --- |
| 1 | `01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da` | `8a80bd7c208221d898c29da2cff4b8870c400495848c83ba3935dfde3f6f8c0c` |
| 2 | `e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899` | `a1549d2ae29bd42d83d228961d23d3eaadc7a2340ccdc1eccebf9a190e8dea14` |

## Validation boundary

The rebuild was byte-compared against both distributed experimental test patches. Prior code-level checks covered 186 synthetic 2 MB/8 MB scenarios, and an independent decoder found exactly 118 changed bytes per disc in three sectors on full-length synthetic inputs, including regenerated parity/checksum bytes. The 0.999L patches have not been applied to verified retail discs here. Cold boot, gameplay, the reported 8 MB submenu freeze, save/load, disc swaps, rendering, and measured load times remain unverified. No changes to MiSTer Main.
