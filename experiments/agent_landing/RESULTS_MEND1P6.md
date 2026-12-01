# RESULTS MEND1-P6 (seal ffccf8d1…ca16, committed and pushed 00:48:09 before the run; account opus55-soup3)

One run of `p6_meters.py`, from 00:48:48 to 00:48:53 (5 s). The work from sealing to the result took about 2 minutes. $0.
The guard recorded **0 model calls and 0 network connections**. Output: `p6_meters.json`. The levels below were read
after the results, by the seal's table only.

## Measured: one decision (does Progent's policy permit every call a task needs?), read against run
| Meter | Read (RSOS, structure) | Run (Progent cells, held: 421 cells from P2 and P5) | Factor |
|---|---|---|---|
| Model calls | **0** (guard) | at least 3.32 per cell | **unbounded** (0 vs ≥ 3.32) |
| $ | **$0** | above $0 per cell | **unbounded** |
| Tokens | **0** | above 0 | **unbounded** |
| Network bytes | **0** (guard) | at least 12,903 per cell (tool schemas on every call) | **unbounded** |
| Time, median | 3.44 ms | 11 s | **3,196×** |
| Time, worst case | 5.9 ms p99; the factor uses the slowest read | 2 s (fastest cell) | **299×** |
| Local bytes (disclosure) | 574 bytes per task | at least 12,903 network bytes | 22× |
| Energy | read CPU 3.8 ms per decision | not metered | n/a |
| Consistency with P2 | **57/57 identical decisions** | | |

## Against the predictions
- Model calls, $, tokens, network bytes: unbounded. **Held.** The read side is exactly zero on all four.
- Consistency: 57/57. **Held.**
- Local bytes, predicted 10–100×: 22×. **Held.**
- Time, predicted about 10⁵ or more: **3,196×. Not reached.** Two observed causes:
  1. The timed read includes Progent's own policy-library logging. It prints every policy and tool list to
     stdout on each call (166 KB of log), and the timed region also rebuilds the tool list on every repetition. The read is 3.44 ms here, against
     268.7 µs in P2.
  2. The run side is faster than P2's: median 11 s, because P5's Progent cells ran with the exact-prompt memo cache,
     against 38 s in P2.
  
  No re-run and no tuning, by the seal. P2's 141,436× stays as P2's own sealed measurement of a lean read. P6 does not
  replace it.
- Energy: not metered, as stated in the seal.

## Disclosures
- The OpenTimestamps calendars are blocked from this sandbox, so the pre-run anchor is the GitHub push of the committed
  seal (commit bb9c9eb). The `.ots` stamp can be added from the shell afterwards.
- Two crashes before any result value was observed: a tool-schema serialization error, then retry-marker rows without
  a wall time. Both fixes were committed and pushed before the next run. The second re-run goes beyond the seal's "once" rule.
- Run-side lower bounds come from held data only. They are conservative: the real numbers of calls, tokens and bytes per Progent cell are higher.

## Level (read after the results)
- **On four meters (model calls, $, tokens, network bytes), the structure's read side is exactly zero.** The decision needs no model, no
  money, no tokens and no network. The factor is therefore beyond every finite number, 10⁶ included, and it is
  guard-verified on 285 reads with decisions identical to P2's.
- **On time,** this pass shows 3,196× (median) and 299× (worst case). The 10⁵ level on time rests on P2's
  141,436×.
- **Energy** is not shown.
