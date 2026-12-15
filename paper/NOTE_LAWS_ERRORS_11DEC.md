# Laws Assembled from Parts of Other Laws, and Where Model Errors Gather: Two Results with Their Boundaries

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Research note, version 1.0 · 13 December 2026 · DOI: [10.5281/zenodo.25140627](https://doi.org/10.5281/zenodo.25140627) · Text: CC BY 4.0; code: Apache 2.0

Every number below comes from sealed runs and names its results file. Records RSOS-W/C-012 and RSOS-W/C-004 on the SRC-X.5 log carry each seal's sha256 and OpenTimestamps proof; the sealed files follow later in the release repository ([rsos-one-seed](https://github.com/r-a-elu-architecture/rsos-one-seed)), where anyone can check them against those fingerprints.

## Abstract

**Law discovery.** For each of the 100 Feynman equations of AI Feynman's benchmark, we held every sub-expression of the *other* 99 as a reusable part and searched for the left-out law with AI Feynman's brute-force search order and shipped alphabet, the held parts placed first. We recovered **34 of 100** exactly, with **0** false recoveries, including all 19 laws the brute-force search can reach on its own. Against the published results of SRBench's 14 methods, the field recovers **73 of 97**, so we are behind on coverage by 39 laws. **3 laws** we recovered are recovered by none of those 14 published methods: I.15.1, II.13.34 and III.4.32. On the 31 laws both recover, our search took a median **223×** less time, partly because it used 20 points where SRBench used 75,000 rows.

**Model errors.** Before the run we wrote that, in multi-step edits written by language models, errors gather in late steps. On 60 sealed cells from two model makers, late steps erred **4.67×** as often as early ones (p = 2.2 × 10⁻⁸). Our second prediction, that dependent steps err at least 3× as often as independent ones, did **not** hold (2.53×). On ProcessBench's expert labels of the first wrong step in 3,400 model-written mathematical solutions, the late/early ratio is **0.97**: the law does **not** extend there.

## Part I. Laws assembled from parts of other laws (C-012)

### 1. The idea

A brute-force search for a formula enumerates expressions by increasing length over an alphabet of variables, constants and operations; its cost to a law is the number of expressions up to that law's length, which grows exponentially. Physics laws, however, reuse each other's pieces: √(1 − v²/c²), ½mv², q/(4πε₀r²) and the like recur across many of them. If every sub-expression of the known laws is held as a single leaf, a law built from k held parts becomes an expression of length about 2k − 1 over those leaves, and may be reached at a tiny fraction of the raw count. The question asked in this run: if one law is left out, can search recover it when the parts of the other 99 are tried first?

### 2. What was written down before the run

The seal (`SEAL_ROW12A.md`) was committed, stamped with OpenTimestamps and pushed before the run, which started on 3 Dec 2026 at 11:23:26 UTC. It fixed:

- **Host.** The 100 Feynman equations from PySR's published copy (`FeynmanEquations.csv`, pinned by sha256), noise-free, no units; 20 training and 20 fresh points per law, drawn after the seal from each variable's own range with a seed derived from the seal's hash.
- **Leave-one-out.** A law's own sub-expressions are never its leaves. Parts come only from the other 99.
- **Search.** AI Feynman's search order and shipped 14-operation alphabet, re-implemented in Python and read as structure; its compiled binary was not run. Leaves in three stages: parts from the law's own section of the book, then the rest of the parts, then the raw variables. Budgets 0.3, 0.5 and 0.7 CPU seconds per stage; maximum length 9.
- **Recovery.** The first training match ends the search; it counts only if the exact form also passes on the 20 fresh points. A training match that fails the fresh check is a false recovery.
- **What counts as met.** All 100 tasks read, 0 false recoveries, and every law the raw search can reach on its own recovered.
- **Base rate, from the build before any data.** 57 of 100 laws need at most 3 held parts; with held parts, 87 laws are within reach against 70 raw.

The comparison with the field's published results was sealed separately (`SEAL_ROW12F_v3.md`, also stamped before it was read): SRBench's per-method results on the same 100 laws at noise 0, read in the way most generous to the field (a law counts as solved if any of 14 methods solves it at any seed).

### 3. Results

| Measure | Value |
|---|---|
| Recovered exactly / false recoveries | **34 / 100**; **0** |
| By stage: own section / rest of the parts / raw leaves | 15 / 17 / 2 |
| Laws the raw search reaches on its own: recovered | **19 of 19** |
| Recovered where the raw search does not reach | 14 valid (II.38.14 not counted: its cover length was overstated, disclosed) |
| Laws in SRBench's release | 97 of 100 (I.26.2, I.30.5 excluded by SRBench; II.11.17 not in the release) |
| Recovered by SRBench's 14 methods / by us / by both | **73** / **34** / **31** |
| Recovered by us and by no published method | **3**: I.15.1, II.13.34, III.4.32 |
| Co-recovered: our time vs the field's fastest solving seed | median **223×** less (7.8× to 2.07 × 10⁵×) |
| Spend; wall time | $0, no model call; 79.7 s for all 100 tasks (16 tasks re-run once after a disclosed crash, 7.3 s) |

![Figure 1. Laws recovered: SRBench's 14 published methods, ours, both, and ours alone (RESULTS_ROW12F.md).](figs/laws_counts.png)

![Figure 2. Time on the 31 laws both recover: the field's fastest solving seed over our search, sorted (RESULTS_ROW12F.md).](figs/laws_factors.png)

The largest factors are on laws where the field's strongest method needed AI Feynman's whole pipeline, about 2.9 × 10⁴ s (I.10.7, 2.07 × 10⁵×; II.13.23, 7.40 × 10⁴×), and a held part of another law filled the role. The smallest are short laws that the field solves in seconds (I.14.3, 7.8×).

**Not held:** the sealed prediction for the comparison put the median factor between 10³ and 10⁵; it came out at 223×, below the range, because the field's fastest solving seeds on short laws take only seconds.

### 4. What this does not show

- **One body of laws.** The parts come from the other laws of the same benchmark, and physics laws share sub-expressions. Recovering a law from them shows reuse across one body of laws; it does not show discovery of laws outside it.
- **Coverage.** The field recovers 73 laws to our 34. The 42 laws it recovers and we do not are listed in the results file. The method is a complement to search, not a replacement.
- **Comparison conditions.** Times are compared across machines (SRBench's cluster times against our CPU seconds) and across data sizes (75,000 rows against 20 points). Noise-free data, no units. PySR is not in this SRBench release.
- **Re-implemented search.** AI Feynman's search order and alphabet were re-implemented and read as structure; its compiled binary was not run.

## Part II. Where model errors gather (C-004)

### 5. What was written down before the run

The seal (`SEAL_MEND1B4.md`) was stamped with OpenTimestamps before any model call. 60 cells: DeepSeek v4.1 Flash and Qwen3.8 Flash on the same 30 seeds, each writing a multi-step JSON-Patch edit. Two predictions, each against its base rate (half of all steps are late by construction), each at p < 0.05:

- **D1:** steps of a dependent kind (whose value depends on an earlier step) err at least 3× as often as independent ones.
- **D2:** late steps err at least 2× as often as early ones.

### 6. Results

| Prediction | Measured | Held |
|---|---|---|
| D2, late ≥ 2× early | 56/1,456 = 3.85 % vs 12/1,456 = 0.82 %: **4.67×**, p = 2.2 × 10⁻⁸ | **yes** |
| D1, dependent ≥ 3× independent | 57/1,957 = 2.91 % vs 11/955 = 1.15 %: **2.53×**, p = 0.0015 | **no** (the threshold was not moved) |

68 error steps counted outside 8 collapse cells (all Qwen, reported apart). Seeds recomputed from the seal's own code: identical. No crash, no re-run. Of the 11 independent-kind errors, 9 sit in two Qwen cells where every step from about step 38 onward fails, a late collapse below the sealed collapse line; reported, not used to re-score.

### 7. The boundary (ROW07P)

To find where the law stops, we sealed (`SEAL_ROW07P_v2.md`, stamped and pushed before the run, 3 Dec 2026) the same late-versus-early test on errors defined by experts instead of by us: ProcessBench (revision 3bdcd537), whose experts labelled the earliest wrong step in 3,400 model-written mathematical solutions (25,697 steps). The quantity is the first-error hazard: among steps not yet past a first error, how often is this the first wrong step?

![Figure 3. Early against late steps on the two hosts: the sealed JSON-edit cells (left) and ProcessBench's expert labels (right) (RESULTS_MEND1B4.md, RESULTS_ROW07P.md).](figs/errors_early_late.png)

| Subset | Late first errors / steps | Early first errors / steps | Late ÷ early | p (one-sided) |
|---|---|---|---|---|
| All (the sealed test) | 684 / 5,197 = 13.16 % | 1,537 / 11,351 = 13.54 % | **0.97** | 0.75 |
| GSM8K | 68 / 546 | 139 / 1,022 | 0.92 | 0.76 |
| MATH | 169 / 1,421 | 425 / 2,945 | 0.82 | 0.99 |
| OlympiadBench | 228 / 1,905 | 433 / 3,917 | 1.08 | 0.16 |
| Omni-MATH | 219 / 1,325 | 540 / 3,467 | 1.06 | 0.22 |

The law holds on its sealed host (multi-step JSON edits, two makers) and does not hold on the first errors of model-written mathematics. Two earlier attempts on GSM8K defined the errors ourselves rather than taking the host's labels; they are disclosed as instrument misses and not counted as evidence either way.

### 8. What this does not show

- The JSON-edit result is 60 cells from two makers; it is not a law of model errors in general.
- ProcessBench measures the first error only; later errors after a first one were not tested.
- The two hosts differ in task, in who defines an error, and in models, so the boundary marks where the law stops, not why.

## 9. Why these two close the series

Both show the procedure at its edge: a sealed prediction, the field's own judge, and the place where it stops. Law discovery is the field where we are furthest behind on coverage and still recover three laws no published method does; the error law is the one where our own boundary test said no.

## 10. Reproduce

The seals' sha256 and OpenTimestamps proofs are in the records; the seals, code, outputs and per-law results follow in the release repository, each checkable against its fingerprint, with its run command in its seal. All runs cost $0 with no model call, except the 60 sealed cells of C-004, whose recorded outputs are rescored without a model.

## References

- Udrescu, S.-M. and Tegmark, M. (2020). AI Feynman: A physics-inspired method for symbolic regression. Science Advances 6(16).
- La Cava, W. et al. (2021). Contemporary symbolic regression methods and their relative performance (SRBench). NeurIPS Datasets and Benchmarks.
- Cranmer, M. (2023). Interpretable machine learning for science with PySR and SymbolicRegression.jl. arXiv:2305.01582.
- Zheng, C. et al. (2024). ProcessBench: Identifying process errors in mathematical reasoning. arXiv:2412.06559.

## Acknowledgements

Analysis and writing assisted by Claude (Anthropic).
