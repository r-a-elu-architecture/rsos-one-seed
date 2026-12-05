# SEAL · ROW 3 · the letter on long series written by others (UTSA): one decision per series at the size the cost law gives for 10^6 (owner 2 Dec; written before the fresh run)

## Landing
Vision: V-1 V-3 · Row: 3 · Gate: G5
Operators: U160 U161 U90 U155
Sources: corpus/chat-6/turns_21nov_1300.md#L18-L20 corpus/chat-7/turns_27nov_whole_state.md#L122 corpus/chat-7/turns_28nov_structure_white_reality.md#L47-L48
Map part: map/STRUCTURAL_MAP_SEED_01DEC.md#L323
Turquoise: the letter is its own address; the held PELT state is the book; one held step reads what the field's search recomputes over the whole prefix (the cost law, L.58: r = 1, factor = c_full(t) / c_read)
Smallest part: one decision at a prefix of >= 9,880 points: the last use of each long series, landed byte for byte on the held state

## 1. What this seal lands (the card's LAST for row 3)
`experiments/row03l/SEAL_ROW03_LETTER.md` section 6 named the next landing: a real, public series of >= 9,880 points, unread
before its seal. `RESULTS_ROW03_LETTER.md`: parity at every step 6,886 / 6,886 on TCPD; time per use against the grid median
24,723x (1,180x to 96,088x); seen data; FOCuS and FPOP not read [measured].

**The claim (one, stated once):** at the last use of each long series, the held state's decision equals the exact PELT optimum
(the host's judge) and the TCPDBench grid's own BIC-selected decision (the field's strongest, on its own output), and costs at
least 10^6x less time than the grid's decision at the same prefix.

## 2. Host: UTSA, written by others, never read by us
- **Source:** the UCR Semantic Segmentation archive (Gharghabi et al. 2017), `https://www.cs.ucr.edu/~eamonn/FLOSS/datasets_seg.zip`,
  downloaded 2 Dec 2026, sha256 83013803203ce47e96e2dcbba3b858f762299441c64425c877921f41120a3d4b: 32 series and one .ppt. No
  license text on the page or in the archive (disclosed).
- **Lengths read before any value [measured, `experiments/row03l/UTSA_MANIFEST.json`]:** 22 of the 32 series have >= 9,880 points
  (10,001 to 40,000); the other 10 (2,000 to 8,761) are left out by length alone. No series is shortened.
- **The form:** `experiments/row03l/utsa_build.py` copies every value's text token verbatim (MATLAB %.7e as published) into the
  JSON form `row03_tcpd.load()` reads, and the authors' labels from each file name (name_window_cp1[_cp2]) into
  annotations.json (no meter uses them). Manifest: the zip, all 33 members and all 23 files written, sha256 each. Data folder:
  `F:\FROM_CLAUDE\utsa_tcpd` (untracked).
- **Never read by us (searched 2 Dec; scope: this repository and `F:\FROM_CLAUDE\cyan1-work`, owner's scope; the rest of the
  disk not searched):** `git log --all -i -S` over this repository's whole history for UTSA, datasets_seg, TiltABP,
  PulsusParadoxus, WalkJogRun, FLOSS: 0 commits, except 2 for UTSA, both substrings inside base64 blobs (an embedded JPEG texture
  in c41abd65, an archive backup in c86b5562), not the dataset. `git grep -w` over the tracked experiments/, real/ and corpus/
  (contents) and their file names, for UTSA, semantic segmentation, datasets_seg, FLOSS, FLUSS and the 15 series-name stems: 0
  hits. `F:\FROM_CLAUDE\cyan1-work` (file names and text contents, outside .venv and .git): 0 hits.
- **The dev / run split, its rule fixed before any result.** The rule is `row03_tcpd.split()`, written in CYAN1 (53e8613c, 28 Nov),
  never changed since (`git log -L` on the function), and pinned in section 8: the series are sorted by the md5 of their name; the first 12 are development, all the others the run.
  It depends on the names only, and it was applied to the 22 names before any value was read and before any development
  number existed. **Why 10 of the 22 run:** the rule keeps 12 for development and gives the run the remaining 22 - 12 = 10;
  no series was moved between the splits, chosen or dropped by any value or result.
- **Development (12; read only in development, 2 of them so far, section 5):** InsectEPG1_50_3802 (17,001),
  RoboticDogActivityY_64_4000 (11,000), PigInternalBleedingDatasetAirwayPressure_400_7501 (14,973),
  PulsusParadoxusSP02_30_10000 (17,521), WalkJogRun2_80_3800_6800 (10,001), InsectEPG4_50_3160 (19,001),
  SuddenCardiacDeath2_25_3250 (12,001), TiltECG_200_25000 (40,000), SuddenCardiacDeath3_25_3250 (12,001),
  GrandMalSeizures2_10_4550 (10,433), GrandMalSeizures_10_8200 (18,432), RoboticDogActivityX_60_8699 (12,699).
- **Run (10; no arm has read them):** RoboticDogActivityY_60_10699 (14,699), PulsusParadoxusECG1_30_10000 (17,521),
  TiltABP_210_25000 (40,000), PigInternalBleedingDatasetCVP_100_7501 (14,973), InsectEPG2_50_1800 (10,001),
  PigInternalBleedingDatasetArtPressureFluidFilled_100_7501 (14,973), WalkJogRun1_80_3800_6800 (10,001),
  Fetal2013_70_6000_12000 (18,000), SuddenCardiacDeath1_25_6200_7600 (12,000), PulsusParadoxusECG2_30_10000 (17,521):
  169,689 uses.
- **Development series are never counted in the run's result.** The run block loads only the run split (`mode run`); every
  number of the level, the 10^6 count and the predictions' check is read from the 10 run series alone. Development numbers
  (section 5) set the predictions only.

## 3. Code
- **Unchanged:** the landing of `experiments/row03l/r3l_land.py` (byte-identical to SEAL_ROW03_LETTER.md section 7, a6316810...):
  `letters`, `places`, `b8`, `Receiver`, and through it `HeldPELT`, `grid_once`, `gamma_bits` of `experiments/soup1/s1_pelt.py`
  and `pelt`, `split`, `load` of `experiments/cyan1/rows/row03_tcpd.py`. The data path is the environment variable `R3L_DATA`.
- **New, disclosed (the parity design, owner 2 Dec):** `experiments/row03l/r3l_land_s.py` runs `r3l_land.series_run`'s landing
  loop line for line, and reads parity at the steps of `parity_steps()` instead of at every step. `experiments/row03l/r3l_launch_s.py`
  aggregates it. `experiments/row03l/r3l_run4.py` runs a launcher with at most 4 processes at once (it wraps `subprocess.Popen` so
  each new process waits for a free slot; the launcher's code and its wall measure are untouched). `r3l_launch.py` is not used
  (its fields read parity at every step).
- **The grid's decision kept whole (owner 2 Dec, no extra run time; new code, disclosed):** at the last use `r3l_land_s.py` runs a
  copy of `s1_pelt.grid_once`'s loop line for line, asserted equal to the pinned `grid_once` in development (section 5) (`GRID`, `named_pen`, `pelt`, `bic_meanvar` of `row03_tcpd`, the same minimum with the same tie order) and keeps
  the chosen configuration (cost, named or manual, value, penalty) and its BIC beside its change points; the held state's BIC is
  recorded too.
- **Parity steps, fixed and listed before the run** (`experiments/row03l/UTSA_PARITY_STEPS.json`): per series, the last use n plus
  50 earlier prefixes drawn without replacement from 1 .. n - 1 by `numpy.random.default_rng([20261202, int(md5(name)[:8], 16)])`:
  510 parity checks. Every-step parity on TCPD is already measured (`RESULTS_ROW03_LETTER.md`, 6,886 / 6,886). Letters
  byte-exact are checked at every step (169,689).

Fields: `r3l_land_s.py` per series: series, n, d, parity_steps, parity_equal, parity_last_equal, first_diff, letters_byte_exact,
escapes, escapes_mismatch, check_end_equal, bits_cyan, bits_blue_b, time_s{cyan, cyan_last_step, blue_b_at_steps{t: s},
cyan_at_steps{t: s}, blue_a_one_use_at_n}, cps_final, grid_final_cps, grid_config{cost, kind, value, pen, bic}, held_bic,
equal_to_grid, scores{held: [f1, cover], grid: [f1, cover]} (only where not equal). `r3l_launch_s.py`
(`experiments/row03l/RESULTS_R3L_utsarun.json`): series, crashed, uses, parity_checked, parity_equal, parity_last_equal_all,
letters_byte_exact, escapes, escapes_mismatch, check_end_equal_all, per_use_cyan{bits, time, energy, money}, per_use_blue_b_bits,
last_use[]{series, n, grid_s, cyan_per_use_s, cyan_last_step_s, factor_grid, factor_grid_last_step, equal_to_grid, grid_config,
held_bic, scores}, pelt_at_steps{median_factor, min_factor, max_factor, n}, grid_equal, cells_ge_1e6_last_step,
factor_grid_last_step_median, cells_ge_1e6_mean, factor_grid_median, wall_s, processes.

## 4. The field, read as structure (RULE_FIELD_AS_STRUCTURE.md)
- **Exact PELT / optimal partitioning** (Killick et al. 2012; `row03_tcpd.pelt`, meanvar cost, penalty 3 log n): the host's judge.
  Its recurrence and pruning are the held state itself; one batch run on the prefix is the parity reference (blue (b)).
- **The TCPDBench grid** (`row03_tcpd.GRID`: 210 PELT runs + BIC selection), the field's strongest form on this judge: its
  selection rule (BIC) is read as the one penalty 3 log n (CYAN1 H4).
- **FOCuS** (Romano et al. 2023; `changepoint-online` 1.2.1, installed; `focus.py` L241-L423, read): one change in the mean, a
  CUSUM likelihood-ratio statistic against a threshold, O(log n) pieces per update.
- **FPOP** (Maidstone et al. 2017; R package fpop 2019.08.26, source read, sha256 3605f6a6...; `src/colibri.cc` L48-L67): penalised
  optimal partitioning in which each point adds the quadratic mu^2 - 2 x_t mu, the Gaussian cost in the segment mean only, with a
  penalty lambda per segment. Read, not run (owner: read, never re-run as a system; no R arm; R 4.6.2 installed and left).
- **FOCuS and FPOP decide mean changes only, so neither is on the host's judge** (change points in mean and variance). The field's
  strongest on this judge is exact PELT / OP and the TCPDBench grid; those stay the comparators. No factor is stated against
  FOCuS or FPOP.

**The rule at the last use, written before the run (owner 2 Dec).** At each series' last use the held state's change points are
compared with the grid's BIC-selected change points.
- **Equal on all 10:** parity with the field's strongest on its own output.
- **Where they differ:** both are scored against the authors' labels (annotations.json from the file names, used as given) with
  TCPDBench's F1 (margin 5) and covering (`row03_tcpd.score`, TCPDBench's metrics code, unchanged); the level holds at that
  series only if ours >= the grid's on both F1 and covering. A series where ours is below on either is not shown, and is named.

**How each comparator is timed.** The grid: one use per series, its last decision (the claim's decision), 10 decisions. PELT:
at the 510 parity steps (51 per series, listed). Cyan: at every step. Nothing else is sampled; no series is shortened.

## 5. Development (dev split only; 2 processes at once; `experiments/row03l/utsa_dev_probe.py`)
`experiments/row03l/devprobe/DEV_UTSA_WalkJogRun2.json`, `DEV_UTSA_TiltECG.json` [measured]:

| Series | n | cyan per use | candidates max | PELT on the prefix at n | grid at n | parity at 3 steps | letters byte-exact |
|---|---|---|---|---|---|---|---|
| WalkJogRun2_80_3800_6800 | 10,001 | 217 us | 123 | 0.858 s | 203.8 s | 3 / 3 | 10,001 / 10,001 |
| TiltECG_200_25000 | 40,000 | 376 us | 134 | 3.604 s | 983.9 s | 3 / 3 | 40,000 / 40,000 |

The new harness before the grid fields were added, `r3l_land_s.py dev WalkJogRun2_80_3800_6800` alone
(`experiments/row03l/rowlogs/utsadev_WalkJogRun2_80_3800_6800.json`) [measured]: parity 51 / 51, the last use equal; letters
byte-exact 10,001 / 10,001; rebuild mismatches 0; end check equal; factor against the grid 1,147,850x (last step).

**The edited harness, the final code (dev split only, WalkJogRun2 alone, through `r3l_launch_s.py`; `rowlogs/utsadev2_WalkJogRun2_80_3800_6800.json`,
`RESULTS_R3L_utsadev2.json`) [measured]:** parity 51 / 51, the last use equal; letters byte-exact 10,001 / 10,001; end check equal;
**the grid's own decision equal to the held state's** (the grid chose cost meanvar, named MBIC, penalty 27.631, BIC -11,247.99;
the held state's BIC -11,247.99); one grid use at n 179.8 s; cyan 152.5 us per use, 162.9 us at the last step;
`factor_grid_last_step` 1,103,910x, `factor_grid` (mean per use) 1,179,377x; PELT at the 51 steps against the held step median
2,177x (85x to 3,624x); wall 197.7 s.

**The assert (`experiments/row03l/utsa_dev_assert.py`; `devprobe/DEV_UTSA_ASSERT_utsadev2.json`) [measured]:** the copied grid loop's
change points equal the pinned `s1_pelt.grid_once`'s on WalkJogRun2 (`grid_once` re-run there, 164.4 s): **true**; fields missing
in the row log: none; in the results file: none; ok: true.

## 6. Predictions per meter (written now; the units of section 5, linear in n between the two series) [computed]
- **Parity on the host's judge:** equal at the last use of every series, 10 / 10, and at all 510 listed steps; every letter
  byte-exact, 169,689 / 169,689; the end check equal on 10 / 10.
- **The grid's own decision at the last use: equal to the held state's on 10 / 10.** Read from the code: `GRID` contains
  ("meanvar", MBIC) and `named_pen` gives MBIC = 3 log n, the held state's exact configuration; the meanvar cost with that penalty
  is the piecewise-Gaussian BIC itself, so the held optimum's BIC is <= every grid run's (CYAN1 H4) and the grid's BIC selection
  returns it, unless another configuration ties it with different change points.
- **Time per use against the grid at the last use** (10 decisions), **read from `factor_grid_last_step`** (the grid's time for its
  decision at the last use over the held state's time for its decision at the same step): about 10^6x (the two 10,001-point
  series; development, final code: 1,103,910x) to about 2.6 x 10^6x (TiltABP, 40,000); median about 1.3 x 10^6x; **>= 10^6 in 8 of 10 cells**
  (the two 10,001-point series sit at the edge); > 1x in every cell. The mean per use in the series (`factor_grid`, as
  RESULTS_ROW03_LETTER) is reported beside it. Energy and money follow time (same factor).
- **Time per use against PELT at the 510 parity steps:** above 1x at every step; the median grows with the prefix (development:
  the PELT at the prefix 0.86 s to 3.6 s against 217 us to 376 us per held step).
- **Bits:** ~1x by design against both (the same code on both arms; development sent 9,726 of 10,001 letters of WalkJogRun2 as
  escapes). No factor claimed on bits.

The 100,000x meter: time, energy, money; the denominator is the field's best form measured on this machine (the grid at that
decision); the structural part that collapses it is the held PELT state (one step on <= 134 held candidates instead of 210 runs
on the whole prefix).

Base rate: what parity scores without the landed letter, measured, not by chance: SOUP1's rebuilt values, 6,885 / 6,886 steps
equal (`soup1/RESULTS_S1_run_row3.json`). Chance level for a whole change-point set is not a meaningful denominator.

## 7. Run block (one run, $0, local; a crash is re-run once and disclosed; an errored series is unread, never a pass)
`R3L_DATA=F:/FROM_CLAUDE/utsa_tcpd python experiments/row03l/r3l_run4.py r3l_launch_s run utsarun`: one process per task (one per
run series), at most 4 at once, in the launcher's order (TiltABP is in the first four). Wall time = the slowest single task plus
the queue, measured by the launcher (`wall_s`). From the units of section 5 [computed]: TiltABP, the slowest single task, about
1,101 s (one grid use 984 s; 51 PELT runs over 1,126,885 prefix points at 90.1 us per point, 102 s; 40,000 held steps at 376 us,
15 s); all 10 tasks about 4,150 core-seconds; wall with 4 slots about 1,122 s. Under 4 processes at once on 4 cores the units may
be slower than in development (2 at once).

Level, read after (row 9's form, SEAL_ROW09_LETTER.md): against the TCPDBench grid (the field's strongest form on this judge),
at parity on the host's judge (equal to the exact PELT at the last use of every series and at the listed steps; every letter
byte-exact) and, by the rule of section 4, with the grid's own output (equal on all 10: parity with the field's strongest on its
own output; where they differ, the level holds at that series only if ours >= the grid's on the authors' labels, F1 and
covering), better on the meter "time per use" read from `factor_grid_last_step` → that meter only, with its value per decision
and the count of decisions at >= 10^6. No factor is claimed on bits (~1x by design) or against FOCuS and FPOP (not on this
judge).

## 8. Pinned (sha256; committed in the code commit before this seal)
Code commit: 476c7021.

```
a6316810a580657a5e8e4bca7bff27daf48e8fba4bc4f7abf48ec9ad99f66c7b  experiments/row03l/r3l_land.py
cda780a0955b9903c4f10c9f9517c068f4902255870302f0d02cb70b6bb2d81e  experiments/row03l/r3l_land_s.py
71f28897a8c6ca7866ca9dca8c9712184ed75171d232db3780383bd59d0cc3d1  experiments/row03l/r3l_launch_s.py
df0e6ed3cd63ee3efaa3041f33b5ef4e01bb4617b952dd62b38a89647e0ddb81  experiments/row03l/utsa_dev_assert.py
b3ca9e8fe33925587b9fb0245ab393609736642c0c47f3673a3635ace94a4559  experiments/row03l/r3l_run4.py
2ce8e0dc8427a50e245cf1d83dcd6ab40ae04c7c0762ee549fbe3265e214d34d  experiments/row03l/utsa_build.py
974976c3d357e15952b236ddc456a055a8138db196e37d2c300dd29e3d529cf8  experiments/row03l/utsa_dev_probe.py
432fe1dbf28205c880226b26fae7c8f3e531e44631157c5c01ba73d8a60d59c2  experiments/row03l/UTSA_MANIFEST.json
6c1f7d11eedff6324a50e5359969141bb6ff96618ae792325158c4b221fa6e7c  experiments/row03l/UTSA_PARITY_STEPS.json
3fc81e9de9991fe43dfb1e0b0fba46c910cd6c874103974d120cad7a01ca1f59  experiments/row03l/devprobe/DEV_UTSA_WalkJogRun2.json
064a841ab6d0490f87720a0836f49b8026e3ed87cb5dc2d7be0a5ceb3737dd17  experiments/row03l/devprobe/DEV_UTSA_TiltECG.json
7e04dd156b1530b465655bd03c4aeeea1a223a5afc09ae1e524c686ba35fb1fa  experiments/row03l/rowlogs/utsadev_WalkJogRun2_80_3800_6800.json
e808f0d437bbb78ec2ec3f96ea06311c7db1878ba1dc054a91fa8392147ef913  experiments/row03l/rowlogs/utsadev2_WalkJogRun2_80_3800_6800.json
dd2a420538df918751640a493c40d2efafe95c65b9ac8365aa0f70d968c0e004  experiments/row03l/RESULTS_R3L_utsadev2.json
5741d410b073466f5cc5803e5712962b1d3148fec1589a6f2799ed3614fb1dc5  experiments/row03l/devprobe/DEV_UTSA_ASSERT_utsadev2.json
7928f65900bc5693f98f1b874d98d4a8840db17c51d889429e9b11f71e52da89  experiments/soup1/s1_pelt.py
26ddbae47622f7b0437344fb2d93756b6b880f3a7bb7bc3ce84dafa757ba5676  experiments/cyan1/rows/row03_tcpd.py
```
