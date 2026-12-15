# RESULTS MEND1-UP (run once after seal 0c13d5c, pushed before the run; 30 Nov 2026)

[measured] raw: RESULTS_HELD_CAUSE_MEND1UP.json, runUP.log.

| Identifier | Places | Worst-meter factor (bits) | Law (sealed) | Ratio | 1 s band | 2 s band |
|---|---|---|---|---|---|---|
| self | 434,629 | **152,240** | 177,401 | 0.86 | yes (105,596-298,034) | yes |

- **U1 held** (within 1 s), **U2 held**, **U3 held** (exact parity on both arms and at the read).
- All five meters at this cell: bits 152,240x, time 225,510x, tokens 1,863,395x.
- Disclosed: the script read 10,385 files and 434,629 places; the pre-seal count read 10,395 files and 434,631 places
  (ten files the script's reader skipped). The point lies 1.13x above the largest the law had seen.
- Scope as HELD-CAUSE: against git's diff + the best compressor; about 1x against a tool that already sends the operator.
