CHRONO CROSS: ANOTHER RESOLUTION
PVM TEST 206 — DISC 1 + DISC 2
Experimental emulator-validated test package, NOT final visual-parity release.

WHAT CHANGED SINCE TEST192
Both discs now use a resident game-side GP1 display-mode guard. It removes the interlace and high-vertical-resolution bits from commands passing through the game's standard writer, including transient requests. Disc2 includes the independently verified menu-geometry/font integration, not just a mode-bit switch. Disc1 menu appearance remains the unfinished Test192 direction; this is not a new polished menu design.

APPLY TO CLEAN ORIGINALS ONLY
Use a BPS-compatible patcher. Do NOT apply to Test192 or any already-patched image. Apply Disc1.bps to the exact original US Disc1 BIN; apply Disc2.bps to the exact original US Disc2 BIN. BPS checks the source; SHA256 identities below are authoritative. No ROM/disc image is included.

Disc1 original: SLUS_010.41, 736651104 bytes
SHA256 01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da
Disc1 output: 736674624 bytes
SHA256 0e41b04394dc211f20908d79a9536d12d48c3d6a175096ac91529b651394cd6e

Disc2 original: SLUS_010.80, 741797280 bytes
SHA256 e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899
Disc2 output: 741820800 bytes
SHA256 e6d84ccc62d505fea598d4fcdbc491eb69298215c4545fae2e6a2d686512a4aa

Keep originals and memory cards backed up. Use separate test copies/cards.
Rename patched outputs to ChronoCross_AnotherResolution_Test206_Disc1.bin and ChronoCross_AnotherResolution_Test206_Disc2.bin to use the included single-track CUE files. Keep each CUE beside its corresponding BIN. Use this matched pair for disc-swap tests. Cold boot the patched image; old emulator save states can retain old executable/menu state and are not a valid installation test.

VERIFIED SCOPE
- Exact source revisions, BPS source/target/patch CRCs, target SHA256 roundtrip and independent reference decoding.
- Disc2 output: all native files preserved except four intended source-matched modifications; owned helper identities, Disc2 metadata, sector addresses, changed-sector EDC/ECC and blank-trailer boundaries independently checked.
- Disc1: cold boot; Continue/NewGame; tested menu routes; native save creation/fresh reload; actual early battle/field return; opening movie; native reset; missing-card recovery.
- Disc2: cold boot; Continue/card selection; NewGame and loading an early Disc1 save correctly request Disc1. Standard frontend disc swap then loads world map; Main menu code reload and native reset/movie verified afterward.
- The listed candidate runs had no unexpected interlaced/high-vertical game-mode requests. Read-only GPU tracing also observed valid 216/240-line active windows. 216 active content lines can be normal within an NTSC 240p signal; it is not itself interlace.

NOT VERIFIED / KNOWN LIMITATIONS
No physical PVM, MiSTer or PlayStation hardware test. BIOS/frontend initial video setup is outside this game patch and is not altered; it is distinguished from executed game mode writes in the trace. No authentic late-game Disc2 memory-card save was available, so late Disc2 gameplay, story disc transition, endings/credits, generic GameOver and every possible scene are NOT validated. Raw source scans and the standard-writer guard are not exhaustive proof against every future computed/alternate write or rendering path. Unknown scene geometry may still need work even when its output mode is progressive.
Menus are incomplete: some typography is narrow/crowded, spacing and size hierarchy do not yet match the goal mockups, and some native artwork/text still needs refinement. Do not treat this as visual parity or a final release. The guard-only Disc2 diagnostic was NOT packaged; this package uses the subsequently tested geometry integration.

WHAT TO TEST ON YOUR PVM
Check cold boot, NewGame/Continue, both card slots, field-to-menu transitions, Status/Elements/Equip/Items/Customize/Save-Load, a battle and movie, and disc swapping with backups. Report any sync loss, visible interlace, missing/cropped text, freezes or save/load issue, including disc, scene and steps. Stop and retain the original save if anything behaves incorrectly.

CREDITS
Chrono Cross and its original artwork/font/game code belong to their original creators and rights holders. This is an unofficial patch, not affiliated with them. Sector EDC/ECC tooling derives from libchdr/MAME cdrom.c by Aaron Giles (BSD-3-Clause). Emulator testing used PCSX-ReARMed/libretro; no emulator, BIOS, ROM, game assets or MiSTer Main modification is included.
