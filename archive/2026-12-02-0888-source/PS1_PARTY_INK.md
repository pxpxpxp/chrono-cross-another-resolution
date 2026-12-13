# PS1 Layout R9 · US 240p party stats

Parent [R8 native ink](PS1_NATIVE_INK.md) at 6e20b83. Private test only.
Keep R8 and R4 as fallbacks. R9 changes three X bytes in the decoded
graphics at 0x34d8, 0x3b0c and 0x40f0. No executable, spacing routine,
vertical, texture, number or message changes. The R4 sampling and R5 t
correction remain intact.

## Why move M.RES. one column?

[170 registered components](ps1-r9-party.csv) cover ten party cards on
Main, Equipment and Status. The stock M.RES. origin is card X + 114
in all ten. R8 uses +114 on Main and +112 in lists 47 and 52. At +114
the period touches the next bright digit in 5,000 of 10,000 modeled
AGL and M.RES. pairs. At +112 the M can touch a faint AGL edge.
[Seven placements](ps1-r9-positions.csv) compare the nearest strokes
on shared rows for every pair of 0–99 values, including padded singles.
This is a stress grid. Frequencies in play are unknown.

R9 uses +113 on all three lists, a deliberate one-column departure from
stock. At threshold 112 there are at least two blank columns to the left
and one to the right. At threshold 1 no pair overlaps, though 5,000 still
touch on the right. R9 trades one column of Main reference accuracy
for separation. It also brings the other two lists one column closer
to stock. All 160 other X anchors agree with the references and all
170 Y anchors retain the half-active-row lift. The 47 and 52 records
match visually. A stock frame alone cannot identify the active list.

## Evidence and limits

- Registration uses the lossless party and equipment WebPs and the
  original pane at 37.5, 160, 172 and 175.5 seconds in the archived
  0.999e comparison. The test searches ±3 columns and ±2 rows using
  native template overlap at level 112. The lowest best Dice score is
  0.9714. The two revision scores measure the native template at each
  proposed X before conversion. The reference fields use original
  draw units. The R9 rectangle is exclusive bright ink at 512 × 224.
  Edge deltas compare projected ink to the registered native template
  in original units. The last four columns map X × 1.25 and Y + 8 into
  a 640 × 240 presentation. These are geometric projections.
- [Numeric fields](ps1-r9-values.csv) use the traced format strings,
  including leading spaces. The ones slots stay fixed. Bright right
  edges vary by up to two columns with digit shape. Among 90 two-digit
  strings per field, 26 bright pairs touch versus 28 before conversion.
  Dim touches rise from 46 to 50. R9 does not change the digits.
- [HP](ps1-r9-hp.csv) covers 500,499 pairs with current from zero to
  maximum and maximum from 1 to 999. The minimum bright gaps around
  the slash are 4 and 6, with at least 7 before INNATE. Moving right
  one improves absolute gap balance for 301,830 three-digit maxima
  cases and worsens 92,980. Short maxima leave a bigger gap because of
  the native right-aligned slots. Keep the stock slash and INNATE.
  List 110 shares those descriptors. The colored orb is unmeasured.
- [Disc replay](test_ps1_party_disc.py) and [host log](ps1-r9-host.txt)
  verify two independent BPS readers on generated inputs, CRC differences,
  sector parity and the direct, cache and two staged copies per disc.
  Both builds and the private ZIP reproduced byte for byte. ZIP SHA-256
  `84ca90bd56a450a65667cc5006d373cd9d7512d66ee415da79b2b9654cf064ee`.
  Only derived measurements and source belong in the repository.

## Reproduce privately

Use extracted R4, R6 (CUEs and instructions) and R8 folders, the pinned
MP4, Python with assertions and NumPy, ffmpeg and Node with sharp.
Use fresh output folders outside this checkout. Compare CSV and log
outputs with the committed records before packaging.

```sh
python ps1_party.py "$R8" "$R9"
python test_ps1_party_disc.py "$R4" "$R8" "$R9"
python test_ps1_party_ink.py "$R4" "$R8" "$R9" "$VIDEO" "$OUT"
node ps1_party_sheet.cjs "$OUT/party-private.json" "$OUT/Chrono_Cross_R9_Party.png"
python package_ps1_party.py "$R6" "$R9" "$OUT/Chrono_Cross_R9_Party.png" "$OUT"
```

Next inspect dim a and s, the four extra digit contacts and forge p/k.
J, X and j have native textures but still lack registered screen samples.
Clean US sources for sectors 934 and 935 remain unavailable. No live
2 MB, 8 MB, hardware, disc change or return-to-field results for R9.
Check repeated returns, both card slots and both discs before promotion.
