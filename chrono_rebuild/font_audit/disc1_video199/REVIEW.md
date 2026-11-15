# Supplied Disc 1: bounded video-path audit

This was a read-only audit. No emulator, disc or production-source changes were made.

## Scope

The original disc SHA-256 was checked against `01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da`.

The scan covered all 313,202 raw sectors: 313,198 Mode 2 Form 1 payloads and four excluded Form 2 sectors. Pattern matching includes Form 1 sector boundaries. The hidden file table contains 6,059 entries before the final sentinel at sector 313,052, including 441 empty markers. Its sector addresses are monotonic. Early empty markers are not the final sentinel; the final report corrects the initial prototype's parsing of them.

## Findings

- One `PS-X EXE` header was found, at sector 38, root 0.
- One exact original startup sequence and one exact original GP1 writer were found, both in root 0.
- All four aligned literal GP1 addresses (`1f801814`) belong to the known resident executable. The sole aligned writer address (`80013c34`) is its known dispatch-table entry.
- No candidate matched `LUI 1f80` followed within 16 instructions by a load/store using that register with offset `1814`.
- The actual attract caller's retained 32-byte region at `800da380..800da39f` matches original sector 445, payload offset 120, root 4. The live trace independently shows that caller reaching the guarded RGB24 mode writer.

No concrete alternate writer was identified by these patterns. This is useful negative evidence, not proof that all video paths are covered.

## Limits

The scan does not decode compressed files or classify every byte as executable. Computed addresses, different instruction sequences, runtime-generated code and the four Form 2 sectors remain outside these tests. A loader could reload root 0 without a second executable header appearing on disc. Root attribution is file-table metadata, not execution proof. Disc 2 is unavailable and unverified.

Repeated raw GP1 writes are not necessarily mode transitions. Clearing mode bits also does not prove correct framebuffer height, clipping, display origin, RGB24 packing, aspect ratio or physical PVM behavior.

## Next high-risk checks

1. A native controller soft reset from a running field or battle, followed by title re-entry. This combines teardown and reinitialization and can expose resident-code reload or stale video-state behavior. Check guard identity before and after, all live mode-write PCs and the actual displayed result. The verified ordinary chord is L1 + L2 + R1 + R2 + Start + Select, subject to native scene gates. Do not substitute frontend reset.
2. Genuine game over and return to title, if safely reachable through normal play. This is distinct from successful battle completion and card loading.
3. Additional naturally reachable movies, including ordinary skip and natural completion. The attract RGB24 interval is covered evidence for that sequence, not all movies.
4. Disc changes and Disc 2 require their own supplied-source audit. They are not covered by the Disc 1 revision manifest.

The parent's later successful native save and cold reload add runtime evidence, but do not replace these remaining checks. No further patch release is authorized by this report.

Reproducible source: `scan.py`. Metadata-only findings: `results.json`.
