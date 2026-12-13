# R15 · Gear headings

[Results and hashes](ps1-r15-checks.txt) · [Builder](ps1_headings.py) · [R14 baseline](PS1_RAILS.md)

Weapon, Armor and Accessories use pre-rendered words on the icon page. Sampling the old art at half height dropped parts of the lowercase strokes. R15 fits new lettering to the existing openings in the frames, using the same 16-color palette. Each row is stored twice. Capitals are six active rows high, most lowercase bodies use five, and the p has one extra row. There is a blank column between letters. The dot on i has its own row. Weapons in the list draws its final s separately, now from the end of Accessories.

The first trial crowded the icons. Moving the starts two or three columns and narrowing the p and c left room for the original rules. The armor icon projects farther right. Coordinates below are the first column and row of each **heading box** in native 512 × 240 captures, before 4:3 presentation. Ink varies within each box.

| Label | Status | Equipment | List | Size |
|---|---|---|---|---|
| Weapon | 78, 99 | 78, 107 | 289, 22 | 41 × 7 |
| Final s in Weapons | — | — | 331, 23 | 6 × 5 |
| Armor | 80, 123 | 80, 131 | 291, 22 | 32 × 6 |
| Accessories | 78, 147 | 78, 155 | 289, 22 | 69 × 6 |

## Verification

- [Host checks](test_ps1_headings.py) compare R14 and R15 on both clean US inputs. The direct, cached and two packed copies agree for the texture and sprite directory. The packed renderer and font stream stays byte-identical. The new archive has a different hash, so the test checks the USFO record directly against the original digest. Renderer, caller overlay, glyphs, palette and unrelated sprite records are unchanged. The builder changes 15 existing sprite records and keeps stage allocations fixed. Both standalone patches and packages reproduced.
- [Live checks](test_ps1_live_headings.py) use PCSX-ReARMed 739260736b4d6ab22921ffd2391762476199c434, PEOPS, HLE, interpreter, 2 MiB. Two independent capture runs reproduced 48 stills and 12 RGB565 clips. Disc 1 uses separate new-game boots for R14 and R15. The comparison covers 990 frame pairs across six clips. Each pair differs only inside the heading boxes. All R15 stroke pixels stayed fixed. Item labels, the Mythril Mail y, underlines, frames, HP, green bars and character animation match R14 in these pairs.
- Serge and Kid have their starting gear. The filled-slot example uses IDs 204, 219 and 225 in temporary RAM. No save writes. Six visits to Kid's Status and returns to the field passed, followed by a menu reopen. Disc 2 reached the title and card selector after Continue. All three Disc 2 samples matched R14.
- No Disc 2 gameplay, disc swap, 8 MiB execution, hardware or load-time measurement. Shared references may appear outside the scenes tested. Keep R14 as the fallback. No release changes.

## Reproduction

Use the private R14 pair in a directory named r14, original US BINs in DISC1 and DISC2, and this source directory in SRC. Use fresh output paths. Patches apply directly to the clean BINs.

```sh
python3 "$SRC/ps1_headings.py" r14 "$DISC1" "$DISC2" r15
python3 "$SRC/test_ps1_headings.py" r14 r15 "$DISC1" "$DISC2"
python3 "$SRC/package_ps1_headings.py" r15 Chrono_Cross_PS1_Layout_240p_R15_Both_Discs.zip
```

Build the [capture harness](capture_ps1_rails.cpp) as in R14. Use an empty private working directory on Linux x86-64. Set B14 and B15 to the independently patched Disc 1 CUE paths. The optional headings route records raw clips and stills for the test. D and F select R14 and R15 respectively. The Disc 2 boot is separate.

```sh
./capture D "$B14" --headings
./capture F "$B15" --headings
python3 "$SRC/test_ps1_live_headings.py" .
```
