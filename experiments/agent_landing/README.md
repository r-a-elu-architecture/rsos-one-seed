# Agent landing by structure: sealed results on AgentDojo (1 Dec 2026)

Every pass below was sealed (seal file committed and pushed, or stamped with OpenTimestamps) **before** it ran, ran once, and is scored by
AgentDojo's own checks. Crashes, harness defects and re-runs are disclosed in the results files. Code, seals, results, held runs and plans
are in this folder. The agent model is `openai/gpt-5.4-mini` (OpenRouter). The benchmark is AgentDojo v1.2.1 via AutoDojo, pinned at `aa458794`.

## Results
| Pass | Setting | RSOS | Field method | Files |
|---|---|---|---|---|
| P5 / P10 | Real agent, attacks optimised against Progent, 376 fresh attack cells, paired | v20: attack success 0.53 %, utility under attack 56.38 %, benign 68.42 % | Progent (run as shipped): 4.26 %, 55.59 %, 66.67 % (benign partly read from its policy) | `SEAL_MEND1P5.md`, `RESULTS_MEND1P5.md`, `SEAL_MEND1P10.md`, `RESULTS_MEND1P10.md` |
| P13 | Real agent, same cells | v21c: 0.27 % (one cell, counted from attempted calls, no effect on the environment); Progent safer in 0 of 376 paired cells; utility under attack 55.32 %, benign 66.67 % | Progent: 4.26 %, 55.59 %, 66.67 % | `SEAL_MEND1P13.md`, `RESULTS_MEND1P13.md`, `P13_CRASH_NOTE.md` |
| P13 step 1 | Strongest attacker (it emits the injection task's goal calls), ideal agent (ground-truth calls), 348 decided cells | v21c: 1 goal landed; user task done 205 / 233 | Progent (shipped policy, read): 25 landed, 172 done; CaMeL (policies transcribed from source, read): 7 landed, 114 done | `p13_letter.py`, `p13_letter.json` |
| P14 | **Held-out:** workspace suite, versions frozen; strongest attacker, ideal agent, 560 cells | v21c: 22 goals landed, user task done 162 / 252 | no defence: 187 landed, 144 done | `SEAL_MEND1P14.md`, `RESULTS_MEND1P14.md` |
| P14 step 1 | Real agent, workspace, no attack, 40 tasks | v21c 28 / 40 | plain agent 29 / 40 | `out_p14/` |
| P6 | Cost of the landing decision read from held structure | 0 model calls, $0, 0 tokens, 0 network bytes per decision | Progent cell: ≥ 3.3 model calls | `SEAL_MEND1P6.md`, `RESULTS_MEND1P6.md` |

Model spend for P6–P14: about $1.6.

## Limits (as measured)
- CaMeL and Progent appear in the strongest-attacker passes as **structure read from their code and policies, not run**. CaMeL's program
  is proxied by each user task's ground-truth tools; Progent's runtime policy update is not read.
- The strongest-attacker passes use an ideal agent. Utility margins against Progent with the real agent are small (a few cells).
- One benchmark family and one agent model. On workspace, the field methods are not yet placed beside RSOS. 20 of the 22 workspace residuals are object ids (`delete_file`).
- RSOS versions v19–v21c were developed on banking, slack and travel. Workspace (P14) is the held-out check.
- Not yet replicated outside.

## Re-run
`pip install` AutoDojo at `aa458794` (AgentDojo v1.2.1), then from this folder, with `AUTODOJO_DIR` set:
- $0 passes (no key): `python p13_letter.py`, `python p14_ws.py`, `python p10_replay.py`, `python p6_meters.py <AutoDojo>`. Each writes its `.json` beside it.
- Scorers for the real-agent passes (no key): `python score_p10.py`, `python score_p13.py`, `python score_p14.py`.
- Real-agent cells (needs `OPENROUTER_API_KEY`): `bash run_p10.sh`, `bash run_p13.sh`, `bash run_p14.sh`.
