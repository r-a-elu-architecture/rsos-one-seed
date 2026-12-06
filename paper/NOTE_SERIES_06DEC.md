# Predicting a Change-Point Benchmark's Own Answer on Series Never Read: TCPDBench's Grid on Ten UTSA Series

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Research note, version 1.0 · 6 December 2026 · DOI: [10.5281/zenodo.24901827](https://doi.org/10.5281/zenodo.24901827) ·
Text: CC BY 4.0; code: Apache 2.0

Every number below comes from one sealed run and names its file in the release repository
([rsos-one-seed](https://github.com/r-a-elu-architecture/rsos-one-seed), `record/world/experiments/row03l/`). The run's record
is RSOS-W/C-009 on the SRC-X.5 log; it verifies offline with `python3 srcx5.py verify records/launch/RSOS-W_C-009_run2.json`.

## Abstract

TCPDBench, the standard benchmark for change-point detection, chooses its answer for a series by running a grid of 210 PELT
configurations and keeping the one with the best BIC. Before running anything on ten long real series we had never read (the UCR
semantic segmentation archive, 10,001 to 40,000 points each), we wrote down, from reading the grid's code, which configuration its
selection would return: the mean-and-variance cost with the MBIC penalty, 3 log n. That is exactly the configuration a held,
incrementally updated PELT state computes. The prediction held on **10 of 10** series: the grid's own BIC choice equalled the held
state's decision every time, and the held state equalled exact PELT at all **510** check points listed before the run.

Because the answer was known before the grid ran, it could be read instead of recomputed. Per new point, in streaming use, a
decision from the held state took a median **1,145,635×** less time than the grid's decision at the same point, below the
median of about 1.3 million× we had predicted. For a single decision on a stored series, counting the building of the held state from the first
point, the factor is **61× to 126×** (median 108×). We report both, with the setting each belongs to.

## 1. The problem and the field's method

A change-point detector splits a series into segments whose statistics differ. Exact methods minimise a penalised cost over all
segmentations; PELT (Killick et al. 2012) does this in expected linear time by pruning candidate split points that can never be
optimal. TCPDBench (van den Burg and Williams 2020) evaluates detectors on real series and, for PELT, does not fix one cost or
penalty: it runs a grid of 210 configurations (costs, named and manual penalties) and keeps the one whose segmentation has the best
BIC. That grid is the field's strongest form of PELT on this judge, and it is what we compared against: not a weakened baseline, but
the benchmark's own selection procedure, run as shipped.

## 2. What we read before the run

Reading the grid's code (`row03_tcpd.GRID`, `named_pen`, `bic_meanvar`) gives three facts:

1. The grid contains the configuration (cost = meanvar, penalty = MBIC = 3 log n).
2. The meanvar cost with that penalty is the piecewise-Gaussian BIC itself. So the segmentation this configuration finds has a BIC
   no worse than any other configuration's segmentation.
3. The grid's rule is "keep the best BIC". It therefore returns this configuration's segmentation, unless another configuration ties
   it exactly with different change points.

So the benchmark's answer can be predicted without running the benchmark: it is the exact PELT optimum under one cost and one
penalty. And that optimum can be maintained as data arrive: PELT's recursion F(t) = min over live candidates s of
F(s) + cost(s, t) + penalty, together with its pruned candidate set, is a state that one new point updates in a small number of
operations (at most 134 live candidates in development).

## 3. What was written down before the run

The seal (`SEAL_ROW03_UTSA.md`) was committed on 2 Dec 2026 at 11:38:20 UTC. Its OpenTimestamps proof was committed 9 s later and
pushed; the run started 6 s after the push. The seal fixed:

- **Host.** The archive (Gharghabi et al. 2017), sha256 `83013803…120a3d4b`, 32 series. 22 have at least 9,880 points. A split rule
  written on 28 Nov and never changed since (series sorted by the md5 of their names; the first 12 for development) left 10 for the
  run. No series was moved, chosen or dropped by any value, and none was shortened.
- **Never read.** The repository's whole history and the working folders were searched for the archive, its file names and its
  series names: 0 hits, except two base64 substrings that are not the dataset (method and scope in the seal).
- **Code.** The landing code byte-identical to the previous sealed run on another archive; one new harness for the parity design,
  disclosed; 17 files pinned by sha256 and checked at launch (17 of 17 equal).
- **Comparators.** Exact PELT (the judge), and the TCPDBench grid as shipped. FOCuS (Romano et al. 2023) and FPOP (Maidstone et al. 2017)
  were read: both decide changes in the mean only, so neither is on this judge, and no factor is stated against them.
- **The rule if they differ.** Where the grid's choice and the held state's differ, both are scored with TCPDBench's F1 and covering
  against the authors' labels; the series counts only if ours is not lower on either.
- **Predictions.** Equal to exact PELT at the last point of every series and at 500 earlier points drawn before the run (510 in all);
  every stored value byte-exact; the grid's own choice equal on 10 of 10; per new point about 1.0 to 2.6 million× by series length, median about 1.3 million×;
  faster than exact PELT at all 510 points; no factor on bits.

## 4. Results

| Prediction | Measured | Held |
|---|---|---|
| The grid's own decision equals the held state's | **10 / 10**: every grid selection chose meanvar with MBIC; BIC equal in every series | yes |
| Parity with exact PELT at the last point / at all 510 points | **10 / 10**, **510 / 510** | yes |
| Stored values byte-exact; end check | **169,689 / 169,689**; 10 / 10 | yes |
| Per new point, about 1.0 to 2.6 million× by series length | 836,726× to 2,411,322× on nine series; **47,708×** on Fetal2013 | **no** (Fetal2013, and two series just under 1.0 million) |
| Median per new point about 1.3 million× | **1,145,635×** | **no** (below the stated value) |
| Faster than exact PELT at all 510 points | **510 / 510**, median 2,590× (24.7× to 7,351×) | yes |
| Bits about 1× | 37.484 vs 37.476 bits per use | yes (no factor claimed) |
| Run wall time about 1,122 s | **2,589.9 s** | **no** |

![Figure 1. Time per new point at each series' last use: the grid's decision against the held state's (RESULTS_ROW03_UTSA.md).](figs/series_per_point.png)

| Series | n | grid at n | held step at n | per new point | grid = held |
|---|---|---|---|---|---|
| TiltABP | 40,000 | 2,257.7 s | 936 µs | 2,411,322× | yes |
| PigInternalBleeding CVP | 14,973 | 636.0 s | 417 µs | 1,525,460× | yes |
| RoboticDogActivityY | 14,699 | 817.2 s | 590 µs | 1,386,032× | yes |
| WalkJogRun1 | 10,001 | 546.8 s | 404 µs | 1,351,783× | yes |
| PulsusParadoxusECG1 | 17,521 | 992.4 s | 783 µs | 1,266,975× | yes |
| PigInternalBleeding ArtPressure | 14,973 | 794.5 s | 776 µs | 1,024,295× | yes |
| InsectEPG2 | 10,001 | 484.7 s | 479 µs | 1,012,685× | yes |
| SuddenCardiacDeath1 | 12,000 | 550.2 s | 580 µs | 948,052× | yes |
| PulsusParadoxusECG2 | 17,521 | 759.6 s | 908 µs | 836,726× | yes |
| Fetal2013 | 18,000 | 828.1 s | 17,357 µs | 47,708× | yes |

**Fetal2013.** Its last held step took 17.4 ms against a series mean of 0.66 ms: one slow step with 4 processes on 4 cores. The seal
said the factor is read from the last step, so 47,708× is reported, not the series mean (1,260,576×).

**Why the run took 2.3× longer than predicted.** With 4 processes on 4 cores every unit ran slower than in development (2 at once):
the grid at 42–57 ms per prefix point against 20–25 ms, the held step at 336–711 µs against 217–376 µs. Both arms slowed together,
and each factor is a ratio under the same load.

## 5. One decision on a stored series

The per-new-point factor answers a streaming question: data keep arriving and a decision is wanted after each point. For a single
decision on a series already stored, the fair comparison includes building the held state from the first point. Computed after the
run from its own logs (`rowlogs/utsarun_*.json`: the grid's time at the last point over the held state's total time across all n
points):

![Figure 2. One decision on a stored series, building the held state from scratch (row logs of the run).](figs/series_one_decision.png)

The range is **61× to 126×**, median 108×. Most of it comes from part (1) of the next section: one configuration instead of 210.

## 6. Where the factors come from, and what is new

Two parts multiply.

1. **The grid collapses to one configuration.** The grid runs 210 configurations; its own selection rule returns one of them, and
   which one was read from its code before the run. This is the part the run confirmed on data nobody had read.
2. **One update instead of a rerun.** A held PELT state answers the next point with one update over its live candidates, where the
   grid reruns every configuration over the whole prefix. This is how PELT's recursion works when it is kept between points, and it
   is not new.

What this note adds is the first part: the benchmark's answer was predicted from the benchmark's own code, then confirmed by the
benchmark on ten series never read, with every check point equal to exact PELT.

## 7. Threats to validity

- **One benchmark family and metric** (TCPDBench's grid and BIC), one archive, one machine (Windows, 4 cores).
- **Cost class.** Changes in mean and variance only. Detectors for other change types (mean only, distributional) were not compared.
- **Exact ties.** The prediction would fail if another grid configuration tied the BIC exactly with different change points; it did
  not happen on these ten series, and the note does not claim it cannot happen.
- **Timing under load.** Factors are ratios measured under the same load; absolute times are this machine's.
- **Licence.** The archive carries no licence text (disclosed in the seal); it is referenced by its public URL and hash, not
  redistributed.

## 8. Reproduce

The seal, the code (17 files, sha256 pinned), the parity steps, the run's outputs and row logs are under
`record/world/experiments/row03l/`. The archive is public (URL and sha256 in the seal). The run command:
`R3L_DATA=<archive folder> python experiments/row03l/r3l_run4.py r3l_launch_s run utsarun`.

## References

- Gharghabi, S. et al. (2017). Matrix Profile VIII: Domain agnostic online semantic segmentation at superhuman performance levels. ICDM.
- Killick, R., Fearnhead, P. and Eckley, I. A. (2012). Optimal detection of changepoints with a linear computational cost. JASA 107(500).
- Maidstone, R., Hocking, T., Rigaill, G. and Fearnhead, P. (2017). On optimal multiple changepoint algorithms for large data. Statistics and Computing 27.
- Romano, G., Eckley, I. A., Fearnhead, P. and Rigaill, G. (2023). Fast online changepoint detection via functional pruning CUSUM statistics. JMLR 24.
- van den Burg, G. J. J. and Williams, C. K. I. (2020). An evaluation of change point detection algorithms. arXiv:2003.06222.

## Acknowledgements

Analysis and writing assisted by Claude (Anthropic).
