# Thirty-Two Million Amplitude Estimates from 192 Held Ones: What Linearity Gives, Stated Before the Run

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Research note, version 1.0 · 10 December 2026 · DOI: [10.5281/zenodo.25028342](https://doi.org/10.5281/zenodo.25028342) · Text: CC BY 4.0; code: Apache 2.0

Every number below comes from one sealed run and names its file in the release repository ([rsos-one-seed](https://github.com/r-a-elu-architecture/rsos-one-seed), `record/world/experiments/row08i/`). Record: RSOS-W/C-011 on the SRC-X.5 log. Classical simulation of the quantum host.

## Abstract

The host asks for many weighted sums of six amplitudes each, every one to a root-mean-square error of at most ε = 10⁻⁶. The field's method estimates each sum from scratch with iterative quantum amplitude estimation (IQAE). Before the run we wrote down the structure that decides the answer: a cell's squared error is exactly the weighted sum of its six amplitudes' own mean-square errors, so a cell can exceed ε only if its amplitudes do. We therefore estimated the 192 distinct amplitudes once, with IQAE as shipped, and read every cell from them with no new queries. On **32,000,000** fresh cells, **0** exceeded ε (maximum 1.08 × 10⁻⁷). **This is linearity, and we say so first:** the run shows that the structure was named before the run, held on every cell, and gave the predicted savings, not a new estimation method. The size of the saving is set by how many cells are read (N), which was fixed in the seal, not measured from traffic.

## 1. The host

Row 8's host is a family of estimation tasks. There are 32 recorded laws, each a vector of six amplitudes (one per position), 192 amplitudes in all. A task (a *cell*) picks, for each of the six positions, one of the 32 laws, and a weight for each position (uniform between 0.5 and 2, normalised); it asks for the weighted sum of the six chosen amplitudes to RMSE ≤ ε = 10⁻⁶, under the host's own error formula. The field's strongest method for each cell is IQAE (Grinko et al. 2021), run as shipped with equal targets: Clopper–Pearson intervals, 100 shots per round, α = ε²/40.

## 2. The structure, written down before the run

With the host's weighted RMSE, √(mean over repetitions of Σᵢ wᵢ (2 estᵢ − 1 − μᵢ)²), the mean over repetitions can be taken per amplitude, so exactly:

**RMSE²(cell) = Σᵢ wᵢ · m(lawᵢ, i)**,

where m is the held amplitude's own mean-square error over its 64 repetitions and the weights sum to 1. A cell can therefore exceed ε only if the weighted mean of its amplitudes' own errors does. If every held amplitude is within ε, every cell is.

## 3. What was written down before the run

The seal (`SEAL_ROW08I.md`) was committed, stamped with OpenTimestamps over its committed bytes and pushed before the run, which started on 3 Dec 2026 at 04:01:02 UTC. It fixed:

- **The library.** 192 amplitudes × 64 IQAE estimates each, built before the seal and pinned by sha256 (`503834e6…`); checked before use.
- **Fresh cells.** N = 32,000,000 drawn after the seal with the host's own draw, from a seed derived from the seal's own hash.
- **Comparator.** IQAE as shipped, frozen (`frame2_inherited.py`, pinned); its per-amplitude query counts measured in the build and summed per cell.
- **What counts as met.** All N cells read and every cell's RMSE ≤ ε; any cell over ε, or unread, is a miss.
- **Predictions.** Most cells within ε (α = ε²/40 keeps each amplitude's own error near ε/2); aggregate saving about N/2048 ≈ 1.6 × 10⁴ per delivered estimate and about N/32 ≈ 1,000,000× when repetitions are matched.
- **Time.** Under 120 s end to end; slowest process predicted at 28 s.

## 4. Results

| Measure | Value |
|---|---|
| Cells read / over ε | **32,000,000 / 0** |
| Cell error: maximum / mean | 1.082 × 10⁻⁷ / 8.66 × 10⁻⁸ |
| Held amplitudes' own error: maximum / median / over ε | 1.17 × 10⁻⁷ / 8.52 × 10⁻⁸ / 0 of 192 |
| Queries per cell after the build | 0 (IQAE alone: 1.35 × 10⁹ per estimate) |
| Reading all cells | 19.2 s of measured compute |
| Queries, all cells: IQAE alone vs the build | 4.33 × 10¹⁶ vs 2.77 × 10¹² |
| Saving per delivered estimate (predicted ≈ 1.6 × 10⁴) | **15,625×** |
| Saving with repetitions matched (predicted ≈ 1,000,000×) | **about 1,000,000×** |

![Figure 1. Queries to deliver all 32 million cells: IQAE for every cell against 192 held estimates read with no new queries (RESULTS_ROW08I.md).](figs/quantum_queries.png)

Time is counted as queries × 10⁻⁴ s, the simulator's unit fixed in row 8's seal; energy and money follow queries through the same meter. Both predicted savings came out as predicted, because both are arithmetic: the build's queries are fixed (192 × 64 estimates), and the alternative's grow with N.

## 5. What this does and does not show

- **The bound holding on all 32 million cells follows from linearity** once the 192 held estimates are within ε. The run checks that the stated structure is exact on the host's own error formula and that the held estimates were good enough; it does not discover a new property of amplitude estimation.
- **The factor's size is a choice.** The aggregate saving is 6N/192 (per held amplitude), so it grows with N. N = 32,000,000 was fixed in the seal; it is not traffic we measured. On real workloads the saving depends on how often the same amplitudes recur, which we did not measure.
- **Simulated host**, not hardware; noise-free circuits; one family of tasks (weighted sums over 32 laws' six-vectors).
- **Prior art:** linearity of expectation; reuse of component estimates across estimands (control variates, common random numbers, memoisation); IQAE itself.

## 6. Why it is in the series

It is the plainest case of the procedure the other notes share: the structure that decides the outcome is written down before the run; the field's own method and the host's own error formula judge it; the predicted numbers come out as predicted; and the limits are stated beside them. A specialist will recognise the mechanism at once, and that is the point of including it: the same procedure applied to a case where the answer is easy to check.

## 7. Reproduce

The seal, the library (sha256 checked before use), the build and run scripts, and the per-cell outputs are under `record/world/experiments/row08i/`. The run command is in the seal, section 6: four processes of 8,000,000 cells each, in chunks of 1,000,000, each under `timeout 120`.

## References

- Grinko, D., Gacon, J., Zoufal, C. and Woerner, S. (2021). Iterative quantum amplitude estimation. npj Quantum Information 7, 52.

## Acknowledgements

Analysis and writing assisted by Claude (Anthropic).
