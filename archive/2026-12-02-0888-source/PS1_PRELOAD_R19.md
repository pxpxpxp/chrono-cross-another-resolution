# R19 private 240p preload test

[Baseline](PS1_PREFLIGHT_R18.md) · [16 cold boots](ps1-r19-preload.csv) · [Checks and hashes](ps1-r19-checks.txt) · [Resident code](ps1_preload19.s)

The 8 MiB path moves 736 of 923 sectors into the opening logos. The remaining 187 sectors start at the normal title request. Only EXE sectors 144 and 146 differ from R18, including parity. The cache, fonts, headings, menus, directory and disc sizes stay intact.

## Observed timing

PCSX-ReARMed HLE interpreter, PEOPS, one process per cold boot. Units are retro_run steps at nominal 60 Hz. Start taps begin at 1100 and 1334. The usual Down and X taps begin at 1784 and 1845. Continue ends at the first legible slot prompt, with the 65% and 95% ink matches and first cursor agreeing. Down at the tested times selected slot two in two steps. No save was loaded.

| Path | R18 | R19 |
|---|---:|---:|
| Disc 1, 8 MiB, X at 1685 to slots | 386 | 92 |
| Disc 1, 8 MiB, usual X to slots | 226 | 69 |
| Disc 2, 8 MiB, usual X to slots | 229 | 69 |
| Disc 1 / 2, 2 MiB, usual X to slots | 68 / 67 | 68 / 67 |
| Disc 1 / 2, second Start to choices, both modes | 290 / 293 | 290 / 293 |
| Disc 1 / 2, 8 MiB, first intro brightness threshold from boot | 940 / 934 | 961 / 951 |
| Disc 1, 8 MiB, Triangle to first Main / reopen | 11 / 12 | 11 / 12 |
| Disc 1, 2 MiB, Triangle to first Main / reopen | 95 / 93 | 95 / 93 |

The movie measurement uses the first frame from 810 through 1099 with over 300 pixels at green 12/63 or higher. This adds about 0.35 and 0.28 seconds respectively. Start was pressed after this threshold. An earlier movie skip or different drive may behave differently. The previous Disc 1 gap of 12 steps versus stock from the second Start to title choices remains. Moving the entire cache delayed the first movie read by 89 steps and missed the earliest tested Down on Disc 1. That prototype was discarded.

## Transfer and recovery

The resident sync function keeps the poll and drain logic. Only a return to 800aa46c with the expanded mirror check and clear title state can trigger the raw read. The early directory has a different file index base. The raw transfer uses verified LBAs 5113–5848 at 80480000 and invalidates the final prefix word before submission. The native file request retains its ID, callback and destination for completion. Only a matching LBA, byte count, destination and uncached boundary word redirect the transfer to 5849–6035 at 805f0000. The unmodified title code still checks both cache signatures before installation. This boundary test cannot detect arbitrary corruption in the middle of a transfer.

The harness compared every byte of the prefix at step 1000 and the entire cache at 1706 / 1709. In separate fault runs it zeroed the final prefix word in disposable RAM. Both reread the full range, matching all 1,890,304 bytes at 2000 / 2003. The usual 2 MiB read logs were identical to R18 on both discs.

The slot and empty-card checks passed on both discs and memory models. Disc 1 passed six Status returns and a final reopen on each. All eleven 2 MiB menu stills matched R18, including Allocate. Use R18 as the reference because the older R15 control predates the Elements edit. The 8 MiB selector differences were confined to the animated cursor. Expanded gameplay samples can show a different third party member, timer and animation phase. Disc 2 gameplay, real saves, swaps, drive variations, MiSTer and console hardware remain open. Retain R18.

## Reproduction

Use the private extracted R18 folder and clean US inputs. The build checks input hashes, the cache extent and digest, three resident windows, unchanged source mappings, sector sealing and target CRC. Both pairs and both ZIPs compared byte for byte. The ZIP contains only BPS files, CUEs, M3U, instructions, checksums and the read-only verifier.

```sh
python3 "$SRC/ps1_preload19.py" "$R18" "$US1" "$US2" build
python3 "$SRC/package_ps1_preload19.py" build Chrono_Cross_PS1_Layout_240p_R19_Both_Discs.zip
```

Apply the standalone pairs separately. Use P1 and P2 stems for R18, L1 and L2 for R19, each with matching BIN and CUE. Follow the R18 clock core preparation for both memory sizes, then run the following in a new working folder.

```sh
bash "$SRC/run_ps1_preload19.sh" "$DISCS" "$CORE2" "$CORE8"
```

For optional GPU replay follow R18 preflight. Use the standard 2 MiB name-entry button sequence for both R19 configurations in capture_ps1_native.cpp and capture_ps1_transitions.cpp, retaining the 8 MiB core and RAM assertions. This removes R18's extra wait during name entry. Use the same H1/H2/H8/H9 title and empty-card routes and the same Disc 1 field routes. Provide the previous run's trace and still directories under R18_RUN.

```sh
python3 "$SRC/test_ps1_preload19.py" preload19/bench check.csv "$STOCK_TRACE" "$R15_TRACE" "$R18_RUN" "$R19_RUN"
```
