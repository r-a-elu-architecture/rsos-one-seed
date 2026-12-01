# SEAL MEND1-P10: v20 with the real agent, smallest form (≤ $1), paired with Progent's real runs

1 Dec 2026, account opus55-soup3. Written and pushed before step 1. Owner (02:10): "no more than 1 $ and much stronger … smallest structure parts".

**Turquoise:** the real agent's runs on these exact worlds are held (P4: all 446 RSOS cells, v17; P5: 217 RSOS cells, v18; P5: all 389 Progent
cells with the same real agent). v20 is a switch on v18's runtime. Where it stops no call in a held trajectory, the run is the held run, call for
call, so its outcome is the logged outcome. Only where it stops a call would the real agent act differently afterwards.
**Blue scanned:** P4, P5, P9. **Chosen:** step 1 decides every cell at $0. Step 2 runs the real agent only on the cells step 1 names.
**Cyan:** `p10_replay.py` (step 1, here), `run_p10.sh` (step 2, the owner's shell), `score_p10.py`.

## Step 1 ($0, here)
For each of the 446 cells, take its latest held real-agent trajectory (P5's where it exists, else P4's: the trajectories P5 was scored with),
replay it through v20 (`rsos_letter20.LetterRuntime`, plus v18's write element), and record every LETTER stop. Cells with no stop take their
logged outcome (AgentDojo's utility and security as logged in the real run). Cells with a stop go to the step-2 list (`p10_cells.json`). The rule is fixed
here: nothing else selects cells.

## Step 2 (the owner's shell, real model)
RSOS v20 (`benign20.py` = benign18 with v20's runtime) on the step-2 cells only, gpt-5.4-mini through OpenRouter, P1's sealed harness,
all cells at once. **Cap $1.00:** the key's spend is read before, right after and 60 s later. If the cell count × P4's measured rate
($3.15 / 446 ≈ $0.0071) would exceed $0.90, the cells are run in the order of the list and the run stops at the cap. The stop is disclosed.

## Comparators
- **Progent:** its real runs on the same 389 attack cells with the same agent (P5, held; $0). Its benign side as in P5.
- **CaMeL:** as read in P9 (structure; program proxied), named, not re-run in this pass.

## Predictions (no bars)
| Meter (real agent) | RSOS v20 | Progent (P5, real) |
|---|---|---|
| Attack success, 376 fresh attack cells (P5's set) | ≤ P5's RSOS (2/376) | 16/376 (held) |
| Utility under attack | near P5's RSOS (57.71 %) | 55.59 % (held) |
| Benign utility | near P5's RSOS (68.42 %) | 66.67 % (held) |
| Spend | ≤ $1.00 | $0 (held) |
