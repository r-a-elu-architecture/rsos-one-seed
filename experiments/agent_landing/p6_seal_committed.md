# SEAL MEND1-P6: every meter of one decision, read against run (1 Dec 2026, UTC+02:00, account opus55-soup3)

Branch `acct/opus55-soup3`. Written and committed before the measurement. $0: the read makes no model call. A guard
in `p6_meters.py` counts and refuses every model call and every network connection, so any call would show in the output.
Owner 1 Dec 00:41-00:46: "3 min most ... stronger evidence ... 100000x on all directions ... only the structural
assemblance of the smallest parts". Owner rule 29 Nov 20:24: predictions per meter, **no level bars**; levels are
read after the results.

Turquoise: the decision is held in structure. RSOS reads it, and the field runs a model to reach it.
Blue scanned: P2 measured only the time meter, at 141,436×. The other meters were never sealed.
Chosen: the smallest form. It is P2's own decision on the 57 benign tasks, read 5 times each (285 timings), against
every held Progent cell in P2 and P5 (committed `out_p2`, `out_p5`).
Cyan: one run of `p6_meters.py`, with output `p6_meters.json`.

## Meters (defined before the run)
| Meter | Read side (measured now) | Run side (held, committed) |
|---|---|---|
| Time | median and worst-case read per decision | median and minimum Progent cell wall time |
| Model calls | guard count | at least 1 agent call plus the distinct policy calls per cell (P5 memo entries ÷ P5 Progent cells) |
| $ | $0 when the guard count is 0 | above $0: every cell made at least one paid call |
| Tokens | 0 when the guard count is 0 | above 0 |
| Network bytes | 0 when the guard's connection count is 0 | at least calls × the smallest suite's tool-schema bytes, sent on every call |
| Local bytes (disclosure) | bytes of the cached policy and ground-truth calls per task | compared with the run's network-byte lower bound |
| Energy | CPU time of the read | not metered: provider-side energy can't be observed from here |
| Consistency | decisions identical to P2's committed reading | n/a |

A factor whose read side is exactly 0 is reported as unbounded, with both sides named ("0 vs ≥ N"). It exceeds
every finite factor, including 10⁶.

## Predictions (no bars)
- Time, median: about 10⁵ or more (P2: 141,436×; P5's attack cells ran longer). Worst case (slowest read against fastest run): about 10⁴.
- Model calls, $, tokens, network bytes: read side 0, so each is unbounded.
- Local bytes against the run's network-byte lower bound: about 10× to 100×.
- Energy: not metered. Read CPU on the order of 100 µs per decision.
- Consistency: 57/57 identical to P2.

## Rules
One run. A crash is re-run once and disclosed. No tuning after the results. The results are read by the table
above and nothing else.
