# RESULTS · ROW 08I · one structure, many representations (seal 26280b8, OTS-stamped and pushed before the run; run started 2026-12-03T06:01:02+02:00)

Read against SEAL_ROW08I.md §3 by run_row08i.py; every number from RESULTS_row08i.json and out_run/cells_p*.jsonl. Classical simulation, $0, 0 model calls; the held library's sha256 checked before use.
Cells read: 32,000,000 of 32,000,000. Weighted RMSE (frame2's formula, against the host's true means): cells over eps 0; maximum 1.082e-07; mean 8.656e-08; eps 1e-06.
The held amplitudes' own RMSE (over their 64 letters): maximum 1.17e-07, median 8.52e-08, over eps 0 of 192.

**Level: exact landing (parity: weighted RMSE <= eps on every one of the N cells)**

| Meter (all N cells) | IQAE alone (held per-amplitude units, never re-run) | Held letters (the build, once; the cells at 0 queries) | Factor |
|---|---|---|---|
| Queries | 4.332e+16 | 2.773e+12 (build) + 0 per cell | 1.562e+04x per delivered estimate; 1e+06x repetition-matched |
| Time at 0.0001 s per query | 4.332e+12 s | 2.773e+08 s | as queries |
| Energy (cyan1.Meter) | 2.816e+14 J | 1.802e+10 J | as queries |
| Money (cyan1.Meter) | $1.565e+07 | $1001 | as queries |

- Per cell: 0 queries against IQAE's 1.354e+09 queries per estimate: unbounded, both sides named. Reading all 32,000,000 cells took 19.22 s of measured compute.
- Two aggregates, both measured: per delivered estimate (row 8's Q: one IQAE run per cell) 1.562e+04x, counting the build's 64 estimates per amplitude; repetition-matched (64 estimates per cell on both sides, as the RMSE is measured) 1e+06x.
- Cost law (VISION_MISSION.md#L125, O25), c_read = 0 queries: r = 1 - 192/(6N) = 0.999999000, factor 1/(1-r) = 1e+06x; the N at which 10^6 is reached: 32,000,000. This counts held amplitudes, not their 64 repetitions; the repetition-matched factor above is its measured form. For time, c_read/c_full = 4.436e-12 (measured read seconds per cell against IQAE's queries x shot time).
- Structure, stated in the seal before the run: RMSE^2 of a cell is the weighted mean of its six held amplitudes' own mean-square errors (exact), so a cell can exceed eps only if a held amplitude's own RMSE does; the N cells read that structure.
- Scope: weighted sums over the 32 recorded laws' 6-vectors, classical simulation of the quantum host, time = queries x shot time; real-traffic N or r not measured. No register entry without the owner's word.
