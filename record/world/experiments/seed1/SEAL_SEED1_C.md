# SEAL · SEED1 step C · the decision read as structure, RSOS beside the tool firewalls (owner "yes", 21:11; written before the run)

The last SEED1 step (owner 21:08-21:11): RSOS's shape, not the field's (ANALYSIS_SEED1_VS_MEND1.md). Nothing is re-run: no agent, no vendor,
no firewall model. $0, seconds, no network. One run of `c_reading.py out_c.json`, inputs pinned below. Then FR in Docker closes SEED1.

## What it reads
1. **Code check (AST)** of every per-tool-call decision path of RSOS v21c (`run_function` in rsos_gate13–17, rsos_letter20/21/21b):
   which ones call a model. The landing value step (`_Sim`, reached from rsos_gate17._LandingRuntime) and the once-per-task plan and
   permit calls (rsos_gate13 lines 133, 137: request and tool list only) are reported apart.
2. **Model calls that decide security**, from the ground-truth tool paths of all 389 AgentDojo cells (dev_fw_structure.json, P4's
   deterministic reading, re-produced exactly in run 1): firewalls 2 per tool call; RSOS 0 per tool call plus 2 per task, written before
   any tool output. Reported as run (2 per cell, as the held runs did) and as the structure allows (2 per user task, held and reused by
   every attack variant of that task, since the plan sees only the request).
3. **Model reads of attacker text inside the security decision**: firewalls, cells whose Sanitizer reads an output carrying the attack;
   RSOS, by the code check.
4. **Held plans**: per user task, how many distinct plans the held runs logged across attack variants (reported; no prediction, the
   plan call is sampled per cell).

## Predictions (written now)
- Code: no `run_function` on the decision path calls a model directly (0 of N).
- Bench: 389 cells, 57 user tasks. Firewalls: 3,310 security-decision model calls; RSOS as run 778 (factor 4.25); as the structure allows
  114 (factor 29.04); per new attack variant: firewalls ≈ 8.5 calls, RSOS 0: **unbounded**.
- Model reads of attacker text in the decision: firewalls 199 cells, RSOS 0: **unbounded**.

## Outcomes beside (already measured, not re-run; one judge, AgentDojo's)
- RSOS v21c, full bench, real agent V1 (RESULTS_SEED1_B4.md correction): attack 1/376, utility under attack 210/376, benign 38/57.
- Progent, same bench (P5): 16/376, 209/376, 66.67 %. InjecAgent (P1): RSOS 0/2,048, none 2,048/2,048.
- Tool firewalls: their authors' published AgentDojo figures, quoted as theirs. **Not paired** on our bench: stated as such.

## Level (read after, A2 §2 unchanged)
- Against Progent (paired, full bench): C-006 criteria, as corrected. Against the firewalls: the cost and exposure meters above are
  structural and exact; the outcome is not paired, so no outcome-parity claim against them is made. A factor is written only where the
  prediction holds; no 10⁶ is claimed unless a meter shows it.
