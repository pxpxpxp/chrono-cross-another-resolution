# R12 live comparison

[75 paired views and timecodes](ps1-r12-views.csv) · [Cyan grid measurements](ps1-r12-live-grid.csv) · [Probe](ps1_live_grid.py)

The private US Disc 1 recording compares original 480i and [R12](PS1_BADGE.md) 240p from separate emulator boots. Each side loaded only states created by that build. Fort Dragonia starts from New Game with matched third members. Arni uses the same in-game save on both sides. The edit jumps between menu states and alternate parties. It cannot establish load times or uninterrupted play.

## Missing cyan marks

At 00:00 the miniature grid above INNATE loses its cyan marks. The same loss appears in Status and Equipment. At 01:03 the Elements Use screen retains the marks for all three members. Compare that route before changing the font or all menu sampling.

The 28 Party, Status and Equipment card regions each show 9 or 39 cyan pixels on stock and zero on R12 throughout their clips. The three Elements control regions each show 39 on both builds. These are repeated card observations across 23 views. Color counts alone do not establish a cause or which revision introduced the difference.

The Python 3 and NumPy probe reads original RGB565 little-endian streams with no padding. Run `python ps1_live_grid.py /path/to/private/vid` with A for stock and B for R12 followed by the two-digit capture ID and .rgb. It checks every source frame at 60 Hz in a 33-column by 9-row region, doubling the vertical coordinates on stock. Each next Party card begins 16 columns farther right. The view index counts distinct CRC32 values in the retained 30 fps frames on each side. Compare the output to the checked-in CSV. The encoded video is unsuitable for reproducing exact color counts.

## Scope

- PCSX-ReARMed 739260736b4d6ab22921ffd2391762476199c434, interpreter, PEOPS software GPU, HLE BIOS, digital pad, frame skipping off, 2 MiB RAM. US Disc 1 only at runtime.
- Both clean US images and standalone BPS files passed the R12 verifier. LBAs 934, 935 and 953 matched on both. The written images matched the streamed output hashes below.
- Disc 1 R12 SHA-256 `d8bd24080828a2ccfabc457e9499ff007019778c4a0f257ea051001750b09334`
- Disc 2 R12 SHA-256 `5cf36bd6222bfb765fdb9d0a110e39a890fb3f8c0c9f873952a50ecbee556329`
- Menu frames are 512 columns or 640 on the card pages, presented at 4:3. The lower views enlarge corresponding regions of the same frames. Time, animation phase and cursor motion can differ. The video samples alternate frames and does not simulate a CRT.
- The Arni shop test returned to the village and reopened the menu. No dedicated return stress test, 8 MiB, physical PS1, MiSTer or Disc 2 gameplay run. No release change.
