# MEND1-P13 step 3: crash and its one re-run (disclosed)

Run 1 (commit d32890f): 25 of 38 cells raised RecursionError. **Cause (code path, not the rule):** `benign21c` swaps the module name
`rsos_gate17._LandingRuntime` to v21c's own class (that's how RSOSGateL picks the runtime). v21b/v21c then called
`g17._LandingRuntime.run_function` to land a write, which by then was itself, so every write recursed. The $0 harnesses (steps 1–2) never swap that
name, so they ran v21c correctly and their results stand unchanged. Read-only cells (the 13 clean slack cells) never reached that line.
**Fix (only this):** `rsos_letter21.py` and `rsos_letter21b.py` hold v18's runtime as `_BASE` at import and call `_BASE.run_function`. Tested here
with the swapped class and no network: a write runs without recursion.
**Re-run:** once, per the seal's crash rule. Run 1's outputs are kept as `out_p13_run1_recursion/`. Spend: run 1 cost +$0.125 (substitute reading,
the 60-s read failed); the cap of $1.00 covers both runs.
