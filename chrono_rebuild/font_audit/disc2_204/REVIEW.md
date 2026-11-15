# Disc 2 geometry port: independent source and extent review

Read-only review of port.py; no build or emulator execution by this reviewer.

## Complete changed-file comparison

Independent whole-file hashing found exactly four changed native roots between original Disc1 and195:0,38,40,226. Every original Disc2 counterpart matches the corresponding original Disc1 logical file SHA exactly. The other compared native files remain unchanged. Full metadata is in changed_roots.json.

Logical sizes:
- Root0:606208 unchanged in length.
- Root38:15512 to32768; physical growth8sectors.
- Root40:140304 to145320; physical growth2sectors.
- Root226:56664 to57344; existing28-sector extent, no physical growth.

Added files6060/6061 are16128bytes each (eight sectors each);6062 is38728bytes (19sectors), not the entire40KiB runtime reservation. Total appended disc storage35sectors. Runtime allocation bounds and disc logical length are different quantities.

## IDs and metadata

Sector37 group tables were independently inspected. Disc2 first halfword is2 rather than1; all other17 inspected group entries match. Group9 base remains37, so local6023/6024/6025 select roots6060/6061/6062. Group2 base remains6033. Group tables are base-index mappings, not monotonic physical extent boundaries; do not infer a group's file count from the next group's base.

Original Disc2 roots6054..6059 are empty boundary aliases at315240; slots6060 onward are zero. After the proven10-sector insertion, aliases move to315250. Append6060 at315250,6061 at315258,6062 at315266; final sentinel6063 at315285. This consumes35 of the shifted150-sector native trailer, leaving115 sectors. Preserve alias flags and each changed file's padding byte.

port.py preserves Disc2 sector23 disc identity and sector37 group table, its ISO executable filename and directory metadata. It updates TOC and PVD volume length, imports only independently source-matched changed native extents, and copies other Disc2 sectors in order. Do not transplant Disc1 sectors23/37 or the whole Disc1 trailer/table.

## Builder review

The current pinned-source builder's cumulative mapping correctly inserts8 sectors at the naming extent and2 at the party extent, then addresses later Disc2 data with the cumulative10-sector shift. Root226 replacement is same physical size. Appended own modules replace only verified zero Form1 payload sectors in the original Disc2 trailer; they do not overwrite native file contents. Source and destination files are distinct and output creation is exclusive.

Mode2 sector MSF address changes are outside the payload EDC region; imported payload/ECC values remain applicable while addresses change. Edited TOC/PVD sectors are regenerated and ECC-checked. Still require an independent completed-output audit: sector count/PVD LE+BE, MSF sequence, all changed-sector EDC/ECC, exact hashes of all intended logical files, unchanged native Disc2 files and metadata, added module hashes/lengths, sentinel and remaining trailer.

Recommended explicit assertions before building: changed roots exactly[0,38,40,226], group9 base37, original Disc2 disc-ID fields preserved, appended end within physical disc and23-bitLBA range, reserved slots6060..6063 originally unused, and exact appended lengths. Current pinned hashes constrain these facts, but assertions make the contract legible and fail closed if refactored.

## Scope and remaining risk

Source/extent evidence supports a controlled private build followed by full validation, not runtime or release approval. Same native code does not prove Disc2 heap pressure, late-game menus, native card recognition or disc-swap teardown/reload. Cold boot must rebuild the new hidden table; do not reuse an old state whose cached table omits appended files. Retain the195resident guard identity through Disc2 transitions. No new runtime ownership or code-cap change is authorized by this port.
