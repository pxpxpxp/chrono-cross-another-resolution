# Test192 interlace audit, 2026-11-15

The latest requirement is whole-game absence of interlaced video-mode changes, not merely menus tested so far.

## Actual execution evidence
All51 retained Test192 trace-bearing logs contain11539 game-side GP1(08) writes, with values08000000/01/02/03/11; none sets interlace bit5 or high-vertical bit2. The existing13-scene summary is a narrower subset.51 initial emulator HLE BIOS GPU initialization writes are identified separately (PC0/RAf0001234 before game CPU execution). psxbios.c gpu_ctl_def contains08000027 and the boot initialization loop sends it; these are not executed game instructions. GPUfreeze also replays registers during state load, but that is not the source of the identified initial08000027 event. This distinction is not a promise that hardware never receives interlaced writes on unvisited paths.

## Static retained capability
Actual192 postshopStatus RAM at80012990 contains SLTI v0,v1,257; at80012994 BNEZ v0,+2 skips the following OR for short displays; at8001299c retained native instruction36100024 is ORI s0,s0,0x24. Thus the native PutDispEnv routine remains capable of selecting high vertical/interlace if invoked with a qualifying display environment. Current converted paths feed224-line/interlace0 environments; no observed game call exercised the branch.

## Conclusion
Test192 has demonstrated progressive output on tested cold load/menu/field paths, but has NOT removed every interlace-capable instruction or proven all whole-game paths. Battle, all FMV cases, unvisited menus, errors and Disc2 remain incomplete coverage. No blind global mask should be claimed safe without checking all GPU-control writers and consumers that poll field/parity state. No MiSTer Main/core/emulator behavior changes are authorized as a substitute for game-side work.

## Expanded reproducible ledger
`audit_all_modes.py` now hashes and reads all65 retained Test192 logs. It finds20,930 game-side mode writes, zero interlace/high-vertical events and65 exact HLE initialization events. `current_trace_ledger.json` records each log hash and counts. These include repeated/replayed paths and must not be interpreted as unique gameplay coverage. The original51-log snapshot above remains historical evidence, not the latest aggregate. The clean-environment naming/intro replay explicitly disables optional research transformations and guest hooks. Static capability and whole-game/hardware gaps remain unchanged.
