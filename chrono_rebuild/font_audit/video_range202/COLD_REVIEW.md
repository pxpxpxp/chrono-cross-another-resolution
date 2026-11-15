# Completed 6,501-frame cold diagnostic

Parser tests passed. The completed log contains 5,155 records and a final marker, with no malformed records or flagged anomalies.

Only the exact ordered first four records (frame0, PC0, RA f0001234, expected reset/origin/range/mode values and prior registers) are classified as initial core setup. A later PC0 record would remain unclassified and visible. The separate native reset at RAM PC8001430c is retained, not discarded.

Guarded game writes:
- Origin05: 3,230 writes, 957 actual register-value changes.
- Mode08: 960 writes, six actual register-value changes.
- Range07: 960 writes, two actual register-value changes.

The only game vertical intervals were16..256 (240 lines, once) and26..242 (216 lines,959 writes). No negative, reversed or above240 interval was logged. RGB24 mode08000011 appeared249 times at GPU frame856..1836. Every game mode was NTSC with interlace and high-vertical bits clear. The parser preserves all horizontal mode variants, including08000003 at frame3278, rather than assuming a fixed width.

Origins included(0,0), (320,0) and(480,0). Alternating origins are retained as real data; no clamping or geometry inference is performed. GPU frame numbering is not assumed identical to the harness's frame counter.

The parent independently reported final pixels identical to the original diagnostic core and resident guard identity intact. This report's own evidence is read-only log analysis, not another emulator run or a claim about every frame or physical PVM behavior. State-restored runs need separately declared restore provenance and sequence analysis; the cold classifier must not silently classify their initialization as gameplay or discard it.
