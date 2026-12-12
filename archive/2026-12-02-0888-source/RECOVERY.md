# Type 128 Equipment digit placement

Type 127 assumed the Y=60 row used the same input columns as M.DEF.
The Equipment setup at 0x801e59e8 and the Y table at 0x801f2414 give
(42,42) for the tested panel. Starting at 0x801d7454, layouts 1 and 16
request list 52 and layout 2 requests 47 and 48. The two recovery
formatters use %2d. Calls at 0x801d7694 and 0x801d7954 use X+150,
Y+79. Digit origins are 192 and 200 at Y=121. The narrow 1 adds one
pixel. The old X=176..199 filter moved the tens to the final slot
and left the units at their input position.

The alternate %3d stat at 0x801e65f0 starts at X+136 on the same row.
Its origins are 178, 186 and 194. This is a separate number path.
The test omits the Recovery label for it.

[Type 128](recovery_fit.py) checks X=178..201 on mode 3 Y=60.
The Y=84 check retains X=176..199. Both use the existing 185, 193,
201 output slots and narrow-1 correction. No glyph data changed.
The two-digit Recovery projection ends at 207 with at least seven
blank columns after the label. A one-digit value moves right one pixel.

## Reproduce

Run from this directory with Python 3 and the December 2 Lighter Pixel
Font BPS pair. Supply the extracted private Type 127 directory for comparison.

```sh
python build_menu_type.py "$DISC1" "$DISC2" out --recovery
python test_menu_type.py "$DISC1" "$DISC2" out --recovery
python test_recovery.py "$TYPE127" out proof.svg
```

[Caller and projection checks](test_recovery.py) compare both discs and
run once on identical modules. The overlay runs with synthetic registers,
stack and stat inputs. External formatting and GPU submission are stubbed.
The test uses the first label descriptor, digit descriptors with modeled
page 0x6d and a companion text packet outside the measured band.
It compares linked masks from sprite and quad inputs. Recovery 0–99
also runs as complete groups. For the alternate number, the test combines
individual masks and checks selected complete groups. The comparison image
isolates the row and doubles vertical scale relative to horizontal.

[Results](type128-recovery.txt) and [BPS checks](type128-tests.txt)
are host evidence. The value ranges are synthetic. A forced Recovery
value of 100 emits a third digit at 208 beyond the two-slot field.
Reachability and clearance there are unknown. Confirm page bits, panel
origin, clipping and other uses of Y=60 on real frames. Check both US discs
in 2 MB and 8 MB at 640×240 including Equipment changes, HP, INNATE,
other menus, saving, repeated returns and disc swap. Clean image application,
emulator and hardware verification remain open.
