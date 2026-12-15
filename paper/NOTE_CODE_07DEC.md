# A Cost Law Fitted Once Predicts Code Bases It Has Never Touched, Beyond Its Own Range

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Research note, version 1.0 · 7 December 2026 · DOI: [10.5281/zenodo.24939084](https://doi.org/10.5281/zenodo.24939084) · Text: CC BY 4.0; code: Apache 2.0

Every number below comes from sealed runs and names its file in the release repository ([rsos-one-seed](https://github.com/r-a-elu-architecture/rsos-one-seed), `record/world/experiments/mend1/`). Records: RSOS-W/C-001 on the SRC-X.5 log.

## Abstract

A code change that renames one identifier can be sent in two ways: as its effect (a diff of every changed line, compressed) or as its cause (the rename operator and its identity, applied by a receiver that already holds the same code base). On 32 sealed cells of CPython's standard library and installed packages we fitted one law for the gap between the two: worst-meter factor = 4.01 × places^0.824, where *places* is the number of occurrences the rename touches. We never refitted it. Before each later run we wrote down the factor it predicts on code bases it had never touched. Inside its range, **12 of 12** cells fell within two standard deviations (×2.82; 9 distinct identifiers). At its top edge, **4 of 4** fell within one standard deviation (×1.68). Beyond the largest host it had seen, **3 of 3** fell within one standard deviation: 434,629 places (measured ÷ predicted 0.86), 386,146 (0.97) and 662,496 (1.02), where the measured factor was **152,240× to 256,818×** fewer bits than git's diff with the best of lzma, bz2 and zlib, at exact parity. Below about 200 places it **over-predicted 6 of 6 cells by 2–5×**: the law's boundary, found by the run and not fitted away.

## 1. The question

Sending the cause of a change instead of its effect is old: refactoring tools, codemods and semantic patches do it. The question here is different: **can the size of the saving be predicted for a code base nobody has looked at, before running anything?** If it can, the saving stops being a measurement after the fact and becomes a property one can plan with, the way an engineer plans with a material's known strength.

## 2. The law and how it was fitted

On 29 Nov a sealed run (HELD-CAUSE, seal `0b07bf7`) measured 32 cells on code written by others (CPython's standard library and installed packages): one rename per cell, both arms rebuilding the same tree byte for byte. The arms:

- **Cause:** the rename operator plus the identity of the code base it applies to.
- **Effect:** `git diff -U0`, compressed by the best of lzma (extreme), bz2 and zlib.

Five meters were measured (bits, tokens, time, energy, money); the worst of them is the one reported. A least-squares fit of log(factor) on log(places) gave factor = 4.01 × places^0.824 (intercept 1.3899, slope 0.8242, residual standard deviation 0.518 in natural-log units). One standard deviation is therefore a factor of e^0.518 ≈ 1.68 either side of the law; two are ≈ 2.82. The fitting cells spanned 239 to 385,183 places.

**Why a power law (our reading, not a measured claim).** The cause has a fixed size: in the far cells it is 216 bits whatever the code base. The effect grows with every place the rename touches, but sub-linearly once compressed, because a compressor finds the repeated identifier and its contexts. A fixed numerator over a denominator growing as places^b gives a factor growing as places^b with b below 1; the fit gives b = 0.824. The same reading predicts the miss: at a few dozen places the compressed diff is dominated by its fixed overhead (headers, file names), so the factor flattens and the single power law over-predicts.

## 3. What was written down before each run

Four seals, each committed and pushed before its run; the last two also stamped with OpenTimestamps:

| Pass (seal) | Where the hosts lie | Prediction |
|---|---|---|
| A (`SEAL_MEND1.md`) | inside the range: the RH formalisation (911eecb), formal-conjectures (04b019a), LeanOpenProblems (6d71225); 4 cells each, ≥ 200 places | P1 ≥ 11 of 12 within ×2.82; P2 exact parity 12 of 12; P3 the factor rises with places (Spearman > 0) |
| X (`SEAL_MEND1_X.md`) | below the range (20–84 places) and at its top edge (192,244–328,237), on home-assistant | X1 ≥ 9 of 10 within ×2.82; X2 ≥ 6 of 10 within ×1.68; X3 parity; X4 rank correlation |
| UP (`SEAL_MEND1_UP.md`) | 1.13× beyond the largest host seen | within ×1.68 |
| FAR (`SEAL_MEND1_FAR.md`) | 1.00× and 1.72× beyond it: transformers, django and home-assistant at pinned commits, together | each within ×1.68 |

The cells were drawn by a seeded rule (seed = the seal commit's first 8 hex digits), so the seal fixed the draw as well as the prediction. The code (`fanout_lazy.py`) was copied unchanged from the fitting run.

## 4. Results

![Figure 1. The law (fitted once on 32 cells) with its one- and two-standard-deviation bands, and every later test cell (RESULTS_MEND1*.md).](figs/code_cost_law.png)

**Inside the range (A).** 12 of 12 cells within ×2.82 (ratios 0.45 to 1.28); exact parity 12 of 12; Spearman 0.255. Disclosed: formal-conjectures had only 8 identifiers with ≥ 200 places of length ≥ 4, so the seeded draw picked `self` four times; those four cells are one identifier, so the 12 cells are 9 distinct identifiers. The factors lean below the law on small hosts (median ratio 0.75).

| Host | Identifier | Places | Measured | Law | Ratio |
|---|---|---|---|---|---|
| RH formalisation | leanprover | 231 | 159 | 355 | 0.45 |
| | Weil | 262 | 505 | 394 | 1.28 |
| | pulls | 268 | 225 | 402 | 0.56 |
| | Mathlib | 281 | 417 | 418 | 1.00 |
| formal-conjectures | self (4 draws) | 329 | 224–225 | 476 | 0.47 |
| LeanOpenProblems | path | 221 | 350 | 343 | 1.02 |
| | Path | 241 | 300 | 368 | 0.82 |
| | lean | 387 | 584 | 544 | 1.07 |
| | None | 752 | 706 | 940 | 0.75 |

**Top edge (X, upper set).** 4 of 4 within ×1.68 (ratios 0.80 to 1.01): `from` 192,244 places 72,724×; `await` 194,456 places 75,679×; `None` 242,578 places 111,281×; `hass` 328,237 places 123,592×.

**Beyond the range (UP, FAR).**

| Cell | Places | Predicted | Measured | Ratio | Time | Tokens |
|---|---|---|---|---|---|---|
| `self` (UP) | 434,629 | 177,401× | **152,240×** | 0.86 | 225,510× | 1,863,395× |
| `None` (FAR) | 386,146 | 160,927× | **156,224×** | 0.97 | 544,693× | 1,548,337× |
| `self` (FAR) | 662,496 | 251,074× | **256,818×** | 1.02 | 485,495× | 2,868,617× |

Bits were the worst meter in every far cell; time and tokens were larger. Per-cell values from `RESULTS_HELD_CAUSE_FAR_self.json` and `_None.json`: the cause is 216 bits in both cells, against 55,472,768 and 33,744,320 bits for the compressed diff. The scripts read 2–3 places fewer than the pre-seal counts in the FAR cells and 2 fewer in UP (files the reader skipped); disclosed in the results.

**Below the range (X, lower set): the miss.** 6 of 6 cells outside ×1.68 (ratios 0.21 to 0.51): measured 12× to 36× against a law value of 47× to 154×. With them, X1 held for 7 of 10 (sealed ≥ 9) and X2 for 4 of 10 (sealed ≥ 6): both **not held**.

One disclosed crash: the first upper-set run shared a temporary git folder with the lower-set job and crashed before any cell finished; it was re-run once, alone, unchanged.

## 5. What the miss shows

The law has no fixed term. At a few dozen places, the diff's own fixed cost and the message's fixed bytes dominate, so a single power law over-predicts there. The domain the runs establish is above about 200 places. A two-term law is the next prediction; it will be sealed before fresh cells and is not fitted on the cells it missed.

## 6. Scope and prior art

- **Against what.** The comparison is against value-carrying methods: a diff and a general compressor. Against a tool that already sends the operator (a codemod, a refactoring script, a semantic patch in the style of Coccinelle) the gain is about 1×, and we claim none.
- **What is new.** Sending a cause instead of its effect is old. What this note adds is a law that predicts the size of the gap on code bases it has never seen, beyond its own range, before the run, and that states where it fails.
- **One kind of change** (an identifier rename), Python and Lean code bases, one machine.

## 7. How a reader can use the law

For a rename touching p places in a code base at least a few hundred places large, the expected saving over a compressed diff is about 4.01 × p^0.824, on the evidence of 19 test cells (12 inside the range, 4 at its edge, 3 beyond it): 13 of the 19 measured within a factor of 1.68 of it, and 19 of 19 within 2.82. Below about 200 places, expect less: 12× to 36× was measured at 20 to 84 places.

## 8. Threats to validity

- **Repeated identifier.** Four of the twelve in-range cells are one identifier; counted as nine distinct, the in-range result is 9 of 9.
- **Small-host bias.** In-range factors lean below the law (median ratio 0.75), consistent with the fixed-cost explanation of the miss.
- **Count differences.** The scripts' reader skipped a few files, so place counts differ by 2–3 from the pre-seal counts; the predictions used the pre-seal counts.
- **One machine** for time and energy; bits and tokens do not depend on it.

## 9. Reproduce (public repositories, no API, minutes)

```
git clone https://github.com/huggingface/transformers && git -C transformers checkout 539b6c4e16c3dc36a4cb26509269a22a96163029
git clone https://github.com/django/django && git -C django checkout c896b3e536e55ca6cf55515b236ba11cfda072b0
git clone https://github.com/home-assistant/core && git -C core checkout 736b7a7ca72b8c63de1077e5f10a26705ddec304
mkdir forest3 && cp -r transformers django core forest3/ && rm -rf forest3/*/.git
python3 -I fanout_lazy_max.py forest3 1 600000 FAR_self 0          # expect about 251,074x (band 149,449-421,804x)
python3 -I fanout_lazy_max.py forest3 1 385184 FAR_None 0 400000   # expect about 160,927x (band 95,790-270,357x)
```

The seals, the code, every results file and the run logs are under `record/world/experiments/mend1/` and `record/world/experiments/held_change/`.

## References

- Padioleau, Y., Lawall, J., Hansen, R. R. and Muller, G. (2008). Documenting and automating collateral evolutions in Linux device drivers (Coccinelle). EuroSys.

## Acknowledgements

Analysis and writing assisted by Claude (Anthropic).
