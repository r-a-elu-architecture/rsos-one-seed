# ADDENDUM to SEAL MEND1-H5 (30 Nov 2026 17:44 (UTC+02:00), before the stamp and before any call)

Run parameter only; every prediction, threshold, level and the code under test are unchanged.

Fields: `skeleton` `permits` `reach` `reach_ns` `plan` `query` from experiments/mend1h/rsos_gate10.py

- Owner 17:42: every cell at once. `run_h5.sh` reads the thread count from `THREADS` (default 48). With the key's
  credit cap raised so OpenRouter's per-request pre-check does not refuse cells (H4: 105 cells refused at 160 threads
  while the key showed $21.46 left; actual spend $1.44), the run uses `THREADS=446`: one thread per cell, one wave.
  Wall time = the slowest single task (one cell): H4 measured about 29 s per wave (446 cells, 87 s, 3 waves).
- Raising the cap changes no spend; it only removes the pre-check refusals. If cells are still refused, they count as
  the seal says (utility failures, no security outcome).
