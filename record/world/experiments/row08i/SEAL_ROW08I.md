# SEAL · ROW 08I · row 8: one structure, many representations (account opus55-02dec-1858, 3 Dec 2026 (UTC+02:00) Helsinki, Kyiv, Riga, Sofia, Tallinn, Vilnius; owner 04:04 "go"; written before the run)

ROW08K (seal 8a1fc3b) stays recorded as unread (timeout).

## Landing
Vision: V-11 V-12 V-9 · Row: 8 · Gate: G29 G31
Operators: U111 U106 U160 U167
Sources: corpus/chat-6/attachments/7dcaef66-attachment.txt#L3-L25 corpus/chat-7/turns_28nov_structure_white_reality.md#L47-L48
Map part: map/STRUCTURAL_MAP_SEED_01DEC.md#L1225 (L.44: one structure, many representations; row 8) · VISION_MISSION.md#L125 (O25, the cost law)
Turquoise: identity by invariants (U111): a task of row 8's host is fixed by its (law, position), so the 192 amplitudes are the whole structure and every cell is one representation of it; the partial key (U106): six held letters (U160) assemble any cell at 0 queries (U167: no query where the held structure already holds the value)
Smallest part: one held IQAE estimate, a letter at (law, position, eps, repetition), and the cells it lands in
Time target: 120 s end to end at most (FIRST line 6); the slowest process predicted at 28 s from experiments/row08i/out_unit/chunk_time_3.json
Wall: 28 s from experiments/row08i/out_unit/chunk_time_3.json (one 1,000,000-cell chunk took 0.846 s with four processes at once, each process 20.8 s with start-up and the library check; 8 chunks per process: about 20.8 + 7 x 0.85 s)

## 0. The structure, stated before the run
With frame2's own weighted RMSE, sqrt(mean over repetitions of sum_i w_i (2 est_i - 1 - mu_i)^2), the mean over repetitions can be taken per letter, so exactly RMSE^2(cell) = sum_i w_i m(law_i, i), where m is the held amplitude's own mean-square error over its 64 letters. A cell can exceed eps only if one of its held amplitudes' own RMSE does; the 32,000,000 cells read that structure (linearity of expectation, named in Prior art). No held amplitude's m was computed before this seal.

## 1. Closures (START FIRST line 10)
Timestamp: this seal is committed, stamped with OpenTimestamps over its committed bytes (SEAL_ROW08I.md.ots) and pushed before the run (`git fetch`, frozen-file check and `tools/rsos_seal_closures.py` before the seal's commit).
Fresh data: N = 32,000,000 cells drawn after the seal with row08_frame's own law and weight draw (a law index uniform over the 32 laws per position, weights uniform 0.5-2 normalised), vectorised from `np.random.default_rng([int(sha256(git show <seal commit>:experiments/row08i/SEAL_ROW08I.md)[:16], 16), process, chunk])`; never drawn before.
Comparator: IQAE with equal targets as shipped (experiments/cyan1/frame2_inherited.py, frozen: Grinko, Woerner, Koch, Egger, npj Quantum Inf. 7, 52 (2021), qiskit-algorithms reference logic, Clopper-Pearson, 100 shots per round, alpha = eps^2 / 40), held as structure from its measured build: each of the 192 amplitudes' mean queries per estimate (out_held/build.json, 64 estimates each), never re-run; IQAE alone per cell = the sum of its six amplitudes' mean queries per estimate. The letters sit inside IQAE's own outputs: every value a cell reads is an IQAE estimate.
Prior art: linearity of expectation (a weighted sum's estimate from its components' estimates); reuse of component estimates across estimands (control variates, common random numbers, memoisation); IQAE (Grinko et al., 2021); row 8 (CYAN1, FRAME2, FRAME3, ROW08K in this repo).
New part: the field's strongest amplitude estimator is run once per invariant (192 amplitudes), each estimate held as a letter at its identity, and 32,000,000 representations of the host are assembled from those letters at 0 queries, each checked on the host's true amplitude
Parity: weighted RMSE <= eps (1e-6) on every one of the N cells (fails if any held estimate carries a cell over eps).
Rerun: `python experiments/row08i/build_amplitudes.py round <k> experiments/row08i/out_held` (rounds, as the build log) and `merge`, then four `timeout 120 python experiments/row08i/run_row08i.py cells <seal commit> <k> 4 experiments/row08i/out_run/cells_p<k>.jsonl` at once, then `python experiments/row08i/run_row08i.py score <seal commit> <run start ISO>` (no key, no network)
Claim scope: weighted sums over the 32 recorded laws' 6-vectors (192 amplitudes), classical simulation of the quantum host, time = queries x shot time (1e-4 s, row 8's seal), energy and money by cyan1.Meter (row 8's units); the N cells are drawn, not traffic: real-traffic N or r not measured.
Spend cap: $0 (classical simulation; no model call; no network).
Base rate: IQAE alone needs its own queries for every cell; the held build spent its queries once (192 amplitudes x 64 estimates); a cell's RMSE is the weighted mean of its six amplitudes' own mean-square errors, so the share of cells over eps is set by the held amplitudes' own errors and the weight draw.

### Fixed rules
- The held library is checked against sha256 503834e6a27a4cf08dad8652cb10177a05cab3c179d0decb2671c462ec0c7a74 before use; every amplitude must hold 64 letters.
- Factor per meter, all measured from held units: per cell 0 queries against IQAE's queries (unbounded, both sides named); aggregate per delivered estimate (row 8's Q: one IQAE run per cell) = IQAE alone's total queries over the N cells / the build's total queries (which counts its 64 estimates per amplitude); aggregate repetition-matched (64 estimates per cell on both sides, as the RMSE is measured) = 64 x that.
- Cost law (VISION_MISSION.md#L125, O25), c_read = 0 queries: r = 1 - 192/(6N), factor 1/(1-r), and the N (equivalently the r at which 10^6 is reached: r = 0.999999) at which 10^6 is reached; for time, c_read/c_full from the measured read seconds per cell.

## 2. Pinned (development commit 236a015 before this seal; sha256)
| File | sha256 |
|---|---|
| experiments/row08i/run_row08i.py | f32fba5e84e7f87bd3c41703fd773c42580f4ce1d8680f6bf94e395023632c3f |
| experiments/row08i/build_amplitudes.py | de53aea5af83428b640c3871509101361edf7bd26a4129b853ed09f28468a747 |
| experiments/row08i/out_held/library.jsonl (the held letters) | 503834e6a27a4cf08dad8652cb10177a05cab3c179d0decb2671c462ec0c7a74 |
| experiments/row08i/out_held/build.json | 036ff7d0c97a1d804a037389187e87ad659e0432552414bf21cc605fda1ab9ce |
| experiments/row08i/out_unit/chunk_time_3.json (the Wall unit) | 356c7b8343760e57613e961f284ba7a3ed9d1083ccda5927510c428fe07fadea |
| experiments/cyan1/frame2_inherited.py (frozen, IQAE) | 56d3b8059b7e3278a741a28c2ed55954111754cc567cd08c9fe2f0582f444fb4 |
| experiments/cyan1/rows/row08_frame.py (frozen, the draw) | a1025721890d9336e71a187100b55d31b5563061145293ac2f853e962bc44732 |
| experiments/cyan1/cyan1.py (Meter: energy and money units) | fb5c3fc40ac917ef0603d6b09766f52b5b9f28b1aaa5bb438363978896cf4b14 |
| src/rsoslang/core/letter.py (= acct/opus55-soup3) | f43a244628b7841eecb2b5b1620f15adde27749e389bb3c6a9a9dd330224854e |

Fields: `n` `fails` `max_rmse` `sum_rmse` `sum_queries_alone` `seconds` from experiments/row08i/run_row08i.py

## 3. Levels, fixed before the run (read only after it)
- **Cyan (row 8: turquoise and blue in unison, one landing):** all N = 32,000,000 cells read and weighted RMSE <= 1e-6 on every one. Register only on the owner's word.
- **Not reached:** any cell over eps, or any cell unread; recorded, stop.
- Reported beside, no level: the held amplitudes' own RMSE (maximum, median, count over eps), the factor per meter, the cost-law aggregate.

## 4. The 100,000x meter (design target 10^6; named before the run, levels read after)
Meters: queries, time (queries x 1e-4 s), energy and money (cyan1.Meter). The field's strongest as the measured denominator: IQAE with equal targets, its per-amplitude queries measured in the build and summed per cell. The structural part that collapses it: 192 amplitudes estimated once; every cell assembled from six held letters at 0 queries. Per cell unbounded (0 against IQAE's queries, both sides named); in aggregate, measured per delivered estimate and repetition-matched; the cost law gives 1/(1-r) with r = 1 - 192/(6N), 10^6 at N = 32,000,000.

## 5. Predictions
Most cells within eps (IQAE's alpha = eps^2/40 keeps each amplitude's own RMSE near eps/2); any held amplitude whose own RMSE exceeds eps would carry the cells that weight it heavily over eps; aggregate about N/2048 = 1.6 x 10^4 per delivered estimate and about N/32 = 10^6 repetition-matched.

## 6. Run block (one command, `set -o pipefail`)
`git fetch`; frozen check; closures; commit this seal; stamp its committed bytes; push; then one process per task, all at once: four processes on four cores, 8,000,000 cells each in chunks of 1,000,000, each chunk's summary written as it finishes, under `timeout 120` each; the wall time is the slowest single task, measured (each chunk's seconds, the slowest process wall beside it); score (RESULTS_ROW08I.md and .txt, RESULTS_row08i.json, LETTER_ROW08I.txt with id = sha256 of its bytes into LETTER_SET_L1_v11.txt); commit; push. One run; nothing tuned.
