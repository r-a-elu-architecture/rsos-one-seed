# RESULTS · ROW 3 · the letter on long series written by others (UTSA) (fresh run after SEAL_ROW03_UTSA.md, sealed 7be8742d; 2 Dec 2026)

Every number as it came out, from `experiments/row03l/RESULTS_R3L_utsarun.json` and its row logs `rowlogs/utsarun_*.json`
[measured]. Pinned files checked at launch: 17 / 17 sha256 equal to the seal [measured]. One run, one process per task (one per run
series), at most 4 at once, the 10 run series only; no crash, no re-run. $0, local.

Held structure: the letter is its own address (U160); the held PELT state is the book; one held step read what the grid recomputed over
the whole prefix.

## Timeline (git and file times, Kyiv)
| Time | Event | Source |
|---|---|---|
| 13:38:20 | seal committed, 7be8742d | `git log` |
| 13:38:29 | its OpenTimestamps proof committed, 69adc604 (3 calendars) | `git log`; `SEAL_ROW03_UTSA.md.ots` |
| 13:38:32 | push of 69adc604 to GitHub completed | reflog of `origin/acct/opus55-soup3`: "update by push" |
| 13:38:38 | run launched (the run's output file created; the pins checked first) | file time of the run's output |
| 13:41:52, 13:44:47 | the other session's 2 START commits (72d6457f, 23a80413), parent 69adc604 | `git log` |
| 14:00:43 and after | fetched (14:00:43), then the local branch fast-forwarded to those 2 commits (no merge commit) | reflog |

The seal was committed, stamped and pushed before the run started (6 s before). The OTS proof is the timestamp of record.

## Against the seal's predictions (section 6)

| Prediction | Measured | Held |
|---|---|---|
| Parity at the last use of every series, 10 / 10 | **10 / 10** | yes |
| Parity at all 510 listed steps | **510 / 510** | yes |
| Every letter byte-exact, 169,689 / 169,689; end check 10 / 10 | **169,689 / 169,689**; rebuild mismatches 0; **10 / 10** | yes |
| The grid's own decision equal to the held state's on 10 / 10 | **10 / 10**: every grid selection chose cost meanvar, named MBIC; its BIC equal to the held state's in every series | yes |
| `factor_grid_last_step` >= 10^6 in 8 of 10 cells | **7 of 10** | **no** |
| Its median about 1.3 x 10^6x | **1,145,635x** | near (below the stated value) |
| > 1x in every cell | **10 / 10** (47,708x to 2,411,322x) | yes |
| Time against PELT at the 510 steps above 1x at every step | **510 / 510**; median 2,590x (24.7x to 7,351x) | yes |
| Bits ~1x by design | 37.484 vs 37.476 bits per use (0.9998x) | yes (no factor claimed) |
| Wall about 1,122 s | **2,589.9 s** | **no** (2.3x the prediction) |

## Per decision (each series' last use; the claim's decision)

| Series | n | grid at n | held step at n | `factor_grid_last_step` | `factor_grid` (mean per use) | grid = held |
|---|---|---|---|---|---|---|
| TiltABP_210_25000 | 40,000 | 2,257.7 s | 936 us | **2,411,322x** | 3,530,548x | yes |
| PigInternalBleedingDatasetCVP_100_7501 | 14,973 | 636.0 s | 417 us | **1,525,460x** | 1,893,088x | yes |
| RoboticDogActivityY_60_10699 | 14,699 | 817.2 s | 590 us | **1,386,032x** | 1,811,001x | yes |
| WalkJogRun1_80_3800_6800 | 10,001 | 546.8 s | 404 us | **1,351,783x** | 1,144,813x | yes |
| PulsusParadoxusECG1_30_10000 | 17,521 | 992.4 s | 783 us | **1,266,975x** | 1,922,297x | yes |
| PigInternalBleedingDatasetArtPressureFluidFilled_100_7501 | 14,973 | 794.5 s | 776 us | **1,024,295x** | 1,457,730x | yes |
| InsectEPG2_50_1800 | 10,001 | 484.7 s | 479 us | **1,012,685x** | 1,182,859x | yes |
| SuddenCardiacDeath1_25_6200_7600 | 12,000 | 550.2 s | 580 us | 948,052x | 1,280,485x | yes |
| PulsusParadoxusECG2_30_10000 | 17,521 | 759.6 s | 908 us | 836,726x | 1,068,412x | yes |
| Fetal2013_70_6000_12000 | 18,000 | 828.1 s | 17,357 us | 47,708x | 1,260,576x | yes |

- **Fetal2013, read as it came out:** its last held step took 17,357 us against a mean of 657 us per use in the same series; one
  step's time under 4 processes on 4 cores. By the sealed rule the factor is read from the last step: 47,708x. The mean per use
  (1,260,576x) is beside it and is not substituted.
- **The mean per use** (`factor_grid`), reported beside as sealed: >= 10^6 in 10 of 10, median 1,369,108x.
- **Why the wall was 2.3x the prediction:** under 4 processes on 4 cores every unit was slower than in development (2 at once):
  the grid per prefix point 42-57 ms against 20-25 ms; the held step 336-711 us per use against 217-376 us [measured, the row logs
  against `devprobe/`]. Both arms slowed together; the factors are each series' own ratio under the same load.

## Level (row 9's form, sealed)
Against the TCPDBench grid (the field's strongest form on this judge), at parity on the host's judge (equal to the exact PELT at
the last use of all 10 series and at all 510 listed steps; every letter byte-exact) and **at parity with the grid's own output on
all 10** (the grid's BIC selection returned the held state's decision in every series, so no series needed the labels), better on
the meter **time per use** read from `factor_grid_last_step`: **>= 10^6x in 7 of 10 decisions** (1,012,685x to 2,411,322x), the
other three 948,052x, 836,726x and 47,708x; median 1,145,635x; > 1x in all 10 → that meter only. Energy and money follow time (the
same factor). No factor is claimed on bits (~1x by design) or against FOCuS and FPOP (not on this judge).

## Not reached, named
- 10^6 in 8 of 10 (predicted): 7 of 10. The three below: SuddenCardiacDeath1 (0.95 x 10^6), PulsusParadoxusECG2 (0.84 x 10^6),
  Fetal2013 (one slow last step).
- The wall prediction (1,122 s): 2,589.9 s.
- FPOP and FOCuS: read as structure, not on this judge (mean changes only).
