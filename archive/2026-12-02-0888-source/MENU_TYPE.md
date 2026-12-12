# Compact menu text, trial 37

This is a private test build on the December 2 Lighter Pixel Font. It includes the layout 0 Main HP, slash and ACC/AGL changes from d5ef383. It changes only 26 character advances in the two compact font tables. The glyph rectangles, heights, digits, punctuation, word spaces, source strings and line positions are unchanged. Existing automatic scale selection can still change a string’s final size. The Status column algorithm remains a host prototype. The Equipment rule experiment is separate.

## How the 40 passes work

Both US BPS hashes are pinned. The direct and staged copies of the two compact fonts must agree before they are measured. The search counts a shared resource once. Every trial has a different SHA-256, including trial 1 as the unmodified control.

Each pass tests 41 strings or fragments from the modules, 15 quoted frame names and 22 stress examples. The 78 samples run in both font roles at 6/8 through 10/8 for 780 measurements per pass, 31,200 overall. Screens are grouped by intended use. Samples measure compact text, including examples from some screens that may use other renderers. They do not establish that the helper draws every string in play.

The search toggles three groups independently (OUbop, BDPRXY, VWvw) and tries five choices for the remaining letters (none, m, Il, ml, mIl). Each selected letter loses one unit of advance only if its original right bearing is two. The letter outlines and left bearings stay intact. The search rejects loss of separation at 8/8 to 10/8 or an overrun of the 136 px frame-name budget. It ranks the rest in order of fewer frame-name contacts, fewer compressed frame names, fewer departures from the spacing target, fewer forced 7/8 contacts, then fewer changes. The target is one blank column after letters except for the single stems I and l, which retain two. This is a design choice.

## Results

| Measurement | December 2 | Trial 37 |
| --- | ---: | ---: |
| Letters outside the spacing target across two roles | 26 | 0 |
| Frame choices with scale below 8/8 | 1 | 0 |
| Adjacent bounds without a blank column in the 15 fitted choices | 2 | 0 |
| Our Favorite Martian, including quotes | 121 px at 7/8 | 136 px at 8/8 |
| Monster’s Mouth, including quotes | 123 px at 9/8 | 135 px at 10/8 |
| Forced 7/8 pairs without a blank column | 92 | 142 |
| Forced 6/8 pairs without a blank column | 210 | 329 |

The two cleared pairs are M–a and a–r in Martian. The name now fills its entire budget. Trials 26–30 and 36–40 all avoid the 7/8 fallback on this path. The final selection retains two columns after I and l and evens out the wider spaces left by the lighter stems. In role 0 the changed letters are OUbopVWvwm. In role 1 they are OUbopBDPRXYVWvwm.

**Keep this experimental.** Forced compression increases the number of adjacent glyph bounds with no empty column. That count uses horizontal bounds, so it includes pairs whose strokes are on different scanlines. It is a stress measure, not a count of observed screen defects. No tested noncontrol variant improves the forced 7/8 count while eliminating the compressed frame choice. The guarded frame-name path stays at or above 8/8 for all 15 choices. The memory-card prompt uses 8/8 in its matched override. Other screens need live scale and clipping checks.

| Screen | Candidate check |
| --- | --- |
| Main | Compare the three party cards, long names, slash centering and the two stat rows. The captured 243/243 predicts 4 and 4 px around the slash. The lower cards predict 3 and 4. |
| Status | Both roles fit all 24,000 host placement checks per disc. Verify live label origins and right edges in both panes before using the separate Status prototype. |
| Equipment | Change Equipment measures 105 px at role 1, 8/8. Check Mythril Mail and a three-digit M.DEF. at the rules. |
| Items | Key Items measures 57 px. Check two-digit counts, icon clearance and description wrap. |
| Elements | Allocate / Use Elements measures 138 px. Check both sides of the slash, icons and wrapped descriptions. |
| Profile | Profile measures 36 px. Check title inset and baseline against its rule. |
| Controller | Controller measures 55 px. The analog fragment shrinks 6 px. Check the independently drawn closing parenthesis. |
| Customize | Check the closing quotation mark on Our Favorite Martian and the 10/8 fit of Monster’s Mouth. |
| Memory card | The block prompt measures 152 px at X=149. Its midpoint moves left by 1.5 px. Verify centering against the actual pane. |

## Reproduce

Run in this directory with Python 3.11+ and system liblz4. Supply the two unmodified December 2 Lighter Pixel Font BPS patches in US disc order. Use an absent directory for output.

```sh
python3 menu_type.py "$DISC1" "$DISC2" 40-passes.json
python3 build_menu_type.py "$DISC1" "$DISC2" type37
python3 test_menu_type.py "$DISC1" "$DISC2" type37
python3 type_figure.py "$DISC1" comparison.svg
```

The [pass log](type37-passes.json) lists every configuration, its per-screen results, both roles’ native text widths and the 15 dynamic choices. [Readback results](type37-tests.txt) include both BPS hashes. The builder follows the December 2 native_weight.py checksum path. It updates the helper FNV, the menu module sum, the direct and cache loads, both compressed module stages, both code and graphics stages, catalog padding and sector parity. It retains the HP builder’s two inferred source sectors. Generated-source replay checks mappings and CRC differences. Absolute clean-disc target checksums still require private clean media.

The image is a plot of stored glyph runs. No live emulator, MiSTer or console capture was made for this build. The 2 MB and 8 MB Status packet fixtures are synthetic. A release decision needs real 640 × 240 observations on both US discs in both memory configurations, including cold boot, returning to the field and a disc swap.
