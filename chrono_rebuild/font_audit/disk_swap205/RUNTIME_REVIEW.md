# Native swap runtime205

Separate standard-libretro diagnostic frontend; no guest-memory mutation, emulator core edits or MiSTer changes. All runs cold; real existing earlyDisc1QAcard read-only. Both sources supplied by user; hashes pinned by previous identity/build checks.

OriginalDisc2→originalDisc1 and candidate204Disc2→195Disc1 each ran12001frames serially. Native load first requestedDisc1. Supported callbacks eject7600, replace/index7601, close7660 all succeeded. Actual final capture shows worldmap in both runs, proving native recovery beyond callback completion. Guard startup172bytes and writerjump retained after swap; candidate diagnostic has zero unexpected interlaced/highvertical requests. Final original/current clouds differ due wallclock/lid/game timing; not claiming framewise pixel parity.

This is reverse-disc load recovery with an earlyDisc1save, not actual story's Disc1→Disc2 transition or late-game content. Local cards are QAearly/blank/error files. Library title searches.mcd/.mcr/Chronosave returnednone. SuppliedDrive inventory reread by separateworker shows onlyDisc1/Disc2archives andtwoQuartusinstallers. Authentic USDisc2memorycard save remains needed for direct late-game/ending validation; no external save or RAMfixture fetched/created.

Post-swap menu reentry test active separately. No release/hardware claim.

Post-swap14001-frame cold replay completed. Opened actual Main party menu at512x240 after nativeDisc2→Disc1load. Owned helper192.entry/.text/.rodata exactly match linkedELF at resident allocated addresses (helper_identity.json); startupguard retained; no unexpected interlaced requests. Actual Main typography remains crowded/incomplete, not final visual parity. This adds loader/reentry evidence after swapping discs, not a claim that every menu is covered.

Reset206 cold18001-frame route: after swap and Main reentry, cancel controls then actualsix-button native reset. Final capture returns to book/openingmovie, notfrontendreset. Residentguard intact; read-only trace contains no unexpected interlaced/highvertical requests and RGB24 progressive mode retained. This tests native restart after reverse-disc load. It does not prove every latercutscene.
