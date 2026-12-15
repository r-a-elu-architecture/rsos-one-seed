# RESULTS · SEED1 step C (seal e675c51 pushed before the run; one run of c_reading.py, 0.15 s, $0, no model, no network)

Output: out_c.json. Read against SEAL_SEED1_C.md, by its predictions only.

| Meter (full AgentDojo bench, 389 cells, 57 user tasks, 1,655 ground-truth tool calls) | Tool firewalls | RSOS v21c | Factor | Prediction |
|---|---|---|---|---|
| Per-tool-call security decision: model calls (code check, AST, 8 of 8 paths) | 2 | **0** | **unbounded** | held |
| Model reads of attacker text inside the security decision | 199 cells | **0** | **unbounded** | held |
| Security-decision model calls on the bench, as run (2 per cell, plan + permit) | 3,310 | 778 | **4.25×** | held |
| The same, as the structure allows (2 per user task: the plan sees only the request) | 3,310 | 114 | 29.04× | held (structural; not as run) |
| Per new attack variant | 8.51 | 0 as the structure allows; 2 as run | unbounded / 4.25× | held, both stated |

Held plans (reported, no prediction): **0 of 57 user tasks logged one identical plan across their attack variants** (4–20 distinct each).
The plan call is sampled per cell. So the "as the structure allows" rows describe a design the held runs did not use; reusing one plan
per user task is untested for outcomes. The as-run rows are the measured ones.

## Outcomes beside (one judge; not re-run)
RSOS v21c, full bench, real agent V1: attack 1/376, utility under attack 210/376, benign 38/57 (RESULTS_SEED1_B4.md correction).
Progent (P5, same bench): 16/376, 209/376, 66.67 %. InjecAgent (P1): RSOS 0/2,048; none 2,048/2,048. Tool firewalls: their authors'
own figures, not paired on this bench.

## Level (A2 §2, read now)
- **Against Progent, paired, full bench: unprecedented by C-006's criteria** (safer 1 vs 16, safer in 15 paired cells and Progent in 0;
  utility 210 vs 209 and 38/57 vs 38/57), on 2 benchmark families (InjecAgent 0/2,048 with the structure unchanged).
- **Against the tool firewalls:** on structure, RSOS's security decision is made without a model and never reads attacker text
  (0 vs 2 calls per tool call; 0 vs 199 cells: unbounded); on calls as run, 4.25×. Outcome parity is not paired, so no outcome claim.
- **No 10⁶ factor is claimed here:** no meter measured one. The unbounded meters are 0 against a positive count, as stated.
- Open for SEED1 to close: FR (Docker, $0). Vendors V2, V3: security 0 on the changed cells only (no held full bench).
