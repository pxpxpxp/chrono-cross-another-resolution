# Disc2 controlled resident guard runtime203

User-supplied archive verified; extraction allowed only safe relative regular BIN/CUE files. Readme not extracted. BIN SHA e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899. ISO boot SLUS_010.80. Independently extracted boot executable byte-identical to Disc1 original, SHA9a5453bf09d7f5c71a6451d255471374fb2d7cc5f3dfb1ea51223a5c88cdda47.

Guard-only candidate modifies sectors39,46 with EDC/ECC verified, SHA85e8915af0571da9bea41726157636686710bf7df317963d09718f97a0c75b61. It has no menu geometry conversion and is NOT a deliverable patch.

Two serial cold tests per source completed without emulator overlap, all through isolated read-only diagnostic202 core. First4301-frame boot/title final pixels identical original/guard,1046 live mode writes and216/240 active ranges. Guard retained in RAM. Second4301-frame opening uses opening197/continue_open.txt: original game executes08000027 producing640x480; guard executes08000003 producing640x240. Original has one live interlace request; guard has none (initial exact core boot defaults excluded separately).

Visual review of actual guard Continue frame shows only background: native480-line menu geometry is not converted and text lies outside visible output. This is an explicit FAILED usability/parity test, not a successful menu patch. A guard is necessary but insufficient. Existing verified Disc1 menu conversion architecture needs independently checked port/ownership on Disc2 despite identical native root files. No release, no hardware claim, no Disc2 late-save/swap/ending coverage.

Raw logs/RAM retained privately. Metadata and own scripts retained here; no game bytes exported.
