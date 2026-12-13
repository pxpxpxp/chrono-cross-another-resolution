# PS1 Layout R10 · Elements and roster scrolling

Private two-disc test from [R9](PS1_MEMBER.md) at 6ec3858. Preserve R9
and R4. [Host log](ps1-r10-host.txt). No public binaries or release changes.

## One adjustment

[The builder](ps1_tablet.py) changes one immediate at 0x801defe4 from 26
to 24. This raises message 163, (Consumable), from active Y 179 to 178
on the Use panel. The existing X 261, header Y 170, description Y 188
and continuation Y 197 stay fixed. R4 glyph sampling, R5 lowercase t,
R6 Items margins, R7 Controller, R8 card prompts and R9 M.RES. remain.

[Ten fields](ps1-r10-tablet.csv) compare the original pane at 45.5 s
with the [host caller](test_ps1_tablet.py) beginning at 0x801dec7c.
All R2 templates fit best at zero displacement within ±2. The video
supplies Tablet and Restores HP (Small) transcriptions. Their indexed
banks, inventory and metadata are fixtures. The control flow, indexed
lookups, ASCII messages, measurements and pen are traced. Formatting,
cursor and SDK calls are intercepted. Glyph 96 before Tablet scores
above 0.98 on the red channel at 152. The two sign sprites use a
page-relative suji origin inferred from the archive, with the weakest
score of 0.7778 on minus. Check the VRAM transfer when possible.
Other video thresholds use mean 112. Right and bottom are exclusive.
The 640 × 240 model scales active X by 1.25 and adds eight to Y.

The opening parenthesis shares two pixels with the R at X 263–264,
Y 376 in native geometry and Y 188 on R9. R9's overlapping pixels
are faint on the parenthesis. This does not establish visible damage
after compositing. R10 clears both and balances the bright gaps.
[Spacing trials](ps1-r10-tablet-gaps.csv) cover three states, eight
flag combinations, six target labels, both converter modes 2 and 7,
digit probes 0–9 at both header origins and a synthetic fourth line.
At threshold 112 the tightest gaps change from 2/0/1 to 1/1/1 rows.
At level 1 they change from 1/−1/1 to 0/0/1. Faint edges can touch.
No other line was moved. The private comparison takes the brighter
pixel at overlaps. Only its first column comes from recorded footage.

[Pink lettering](ps1-r9-pink.csv) checks all 52 letters at four levels
using the selected name's RGB modulation. Each uses the odd source
rows alone. Both M and m keep three stems at 112. Four-connected
counter counts change for a and s, with no change in eight-connected
component counts. J, X and j still lack registered in-menu samples.

## Roster correction

[Host input replay](test_ps1_scroll.py) walks 872 cursor and offset
states with up, down and idle at ready boundaries. It stubs asynchronous
loading, sound and visibility. Actual indexed draw loops call visibility
for consecutive IDs even across the empty row. [All 61 windows](ps1-r9-scroll.csv)
end at IDs 16–43 for 17 slots or 11–43 for 12 slots. The five previous
long-panel probes were hypothetical. Only Radius from the recorded
order can end the long list, with no overlap. IDs 17–43 use synthetic
names. In the short panel Razzly at offset 2 shares one bright pixel
with the frame and Zappa at offset 3 shares six faint pixels. No live
scroll, custom names or selection availability proven. Keep both frames.

[Footer and prompt tests](ps1-r9-actions.csv) exercise records 129–131,
the choice prompt and both answers. Minimum gaps are one column between
letters and four to mapped buttons. The recorded choose/confirm text
and icon at 175.5 s score 0.9302 and 0.9773. Other rows are traces.

## Verification and reproduction

Build twice in fresh directories. Compare SHA-256 with the host log.
The [disc test](test_ps1_tablet_disc.py) checks four copies, sector parity,
CRC differences and two readers over generated sources. Both standalone
BPS files and both private ZIP builds matched byte-for-byte. ZIP SHA-256
`f5a8dce2938dfe1dea195946e55b6d100dc7d46230fb1a8cc76c6fcc56883f6c`.

```sh
python test_ps1_scroll.py "$R2" "$R9" "$VIDEO" "$OUT"
python test_ps1_tablet.py "$R2" "$R9" "$VIDEO" "$OUT"
python ps1_tablet.py "$R9" "$R10"
python test_ps1_tablet_disc.py "$R4" "$R9" "$R10"
python ps1_tablet_chart.py "$R2" "$R9" "$R10" "$VIDEO" "$OUT/private.json"
node ps1_tablet_chart.cjs "$OUT/private.json" "$OUT/Chrono_Cross_R10_Elements.png"
python package_ps1_tablet.py "$R6" "$R10" "$OUT/Chrono_Cross_R10_Elements.png" "$OUT"
```

Use the prior unpacked folders, Python with NumPy and SciPy, ffmpeg,
Node and sharp. Keep outputs private. Both R9 direct copies depend on
clean LBA 953. Its reconstructed body comes from the staged overlay.
The [included verifier](verify_r10.py) checks sectors 934, 935 and 953
against clean source files before application. Only synthetic checks and
mutation rejection ran here. Both clean BINs, live disc changes, 2 MB
and 8 MB returns, and hardware are outstanding.

Next check unselected boosted lettering (0x909090), one- and two-digit
quantities, and full 11-slot lists. The current Tablet test uses one
selected entry. Inspect the distinct 0x801e28xx path before extending
the label change elsewhere.
