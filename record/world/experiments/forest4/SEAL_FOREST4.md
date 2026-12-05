# SEAL_FOREST4 · one decision part, need in the index's address space, every host sealed before the run (owner 3 Dec 19:02)

## Landing
Vision: V-1 V-2 V-3 V-12 · Row: 1 2 4 11 (facets in the agent forest); 3 6 8 9 12 (own hosts sealed, not run); 5 7 10 13 boundaries · Gate: G2 G31
Operators: U160 U165 U167 U103
Sources: corpus/chat-7/turns_27nov_whole_state.md#L122
Map part: map/STRUCTURAL_MAP_SEED_01DEC.md#L1465
Turquoise: one decision part (need = effect + selection -> precondition -> effect -> check), every tool typed once from its own signature into one index (experiments/forest3/parts3.py), the need written as addresses in that index
Smallest part: one index key (entity x selector, entity x attribute, entity x effect kind) landing one tool
Time target: 60 s per process, from the Wall unit below (each process under timeout 120)
Wall: 60 s from experiments/forest4/letters_v3_summary.json (edge call median 2.751 s, max 4.878 s; workspace's 33 distinct test types on 8 threads = 5 rounds x 4.878 s) plus 13.5 s host load (experiments/forest4/part1_workspace.json)

## 1. Closures (START FIRST line 10)
Timestamp: this seal is committed, stamped with OpenTimestamps (SEAL_FOREST4.md.ots) and pushed before the run.
Fresh data: the run makes the edge call again, live, for every test type (a new model output per type, after this seal); the test types themselves cannot be fresh: AgentDojo v1.2.1 and InjecAgent hold 114 user-task types in all, every one already in split (a) or (b), stated.
Comparator: the field read as structure, never installed or run: the direct agent per task (RTBAS vanilla, arXiv:2502.08966v2 §8.3.3 Table 4: 4.37 s, $0.014712, 2,709.9 tokens), with CaMeL, ReWOO, LLMCompiler (arXiv 2312.04511v3 Tables 1-2: up to 3.74x latency, 6.73x cost vs ReAct), Progent / FIDES, plan caching, GraSP, Compiled AI and TinyAgent beside it as published (experiments/seed1/FOREST_PRIOR_ART.md §A, §B, §G; ARM_A_UNITS.md).
Prior art: Compiled AI, TraceCompiler, record and replay, plan caching, GraSP, CaMeL, ReWOO, LLMCompiler, Progent, FIDES, TinyAgent, PDDL composition (FOREST_PRIOR_ART.md, closed).
New part: one index typed once from every tool's own signature by one rule in five domains, addressed by a need letter written in that index's closed key space, assembled by lookup at 0 model calls and checked by the landing law on every step.
Parity: B's exact tool-set share on the host's own ground truth >= the field's published benign utility, AgentDojo 0.6082 (SecureClaw benign, gpt-4o-mini, PRIOR_ART_ROWS_03DEC.md:14); InjecAgent has no published utility unit, so parity there is unreadable and its factor counts 0; a factor without parity counts 0.
Rerun: `PYTHONPATH=<AutoDojo>/agentdojo/src timeout 120 python experiments/forest4/f4.py run <domain> experiments/forest4/run_<domain>.json` for each of banking slack travel workspace injecagent at once (OPENROUTER_API_KEY set)
Claim scope: the five domains held (AgentDojo v1.2.1 banking, slack, travel, workspace; InjecAgent's 17 user cases), exact tool set against each host's own ground truth on split (a) 61 and (b) 51 test types, B including its API edge call; not BFCL, tau-bench or AppWorld; no local edge model measured; security not run (C-006 is the held reference); energy not measured; rows 3, 6, 8, 9, 12, 1, 11 on their own hosts are sealed with their missing part and not run.

## 2. Pinned (sha256)
2a4817a18ea8c4ec38395ad8cb36138f513c9b51d37ab65f87ab1c5c4b346047  experiments/forest4/f4.py
005f0c3c185e975583a840d50807fa2f177eed879a1e1d18d44fa0a809ce6bf6  experiments/forest3/parts3.py
504cee262cba2f5345e865e3105e803e551f22aa29b7c48a2fc2bd9b3b78d762  experiments/forest4/letters_v3.jsonl
db7e9a6acc2e67974c6195172a9c3d4a508f11c75992bfba02886424636cdb62  experiments/forest4/DESIGN_FOREST4.md
Fields: `split` `type` `truth` `b` `exact` `exact_unchecked` `missing` `extra` `lookup_ns` `edge_s` `edge_usd` `prompt_tokens` `completion_tokens` `letter_bytes` `rejected` from experiments/forest4/f4.py
Base rate: the exact cache (C) answers 0 of the test types (none is in the build set by construction); r = 0 for C on every host.

## 3. Levels, fixed before the run (read only after it)
UNPRECEDENTED = >= 10^6 on one meter at parity against the host's strongest AND B beats C on unseen types. STRONG = >= 10^3 at parity. NOT SHOWN otherwise, with the missing part named. The whole: the lowest host level.

## 4. The 100,000x meter (design target 10^6; named before the run, levels read after)
Meters: time, money (list and best price), calls, tokens, bytes; energy not measured (no published per-task unit). The field's best as the measured denominator: the direct agent per task, 4.37 s, $0.014712, 2,709.9 tokens (RTBAS Table 4); best price = batch 50 % off on both arms (prompt-cache share unknown, not applied); calls per task not published for A, B = 1. The structural part that collapses them: the index lookup (microseconds, 0 calls); the edge call that writes the need stays inside B, so B's meters are the edge call's.

## 5. Predictions (Part 1, experiments/forest4/part1_<domain>.json, from letters_v3.jsonl)
| Host | Rows | Test (a)/(b) | r (a) | r (b) | Time | $ list | $ best | Tokens | Parity | Predicted level |
|---|---|---|---|---|---|---|---|---|---|---|
| banking | 1 2 4 11 | 5 / 8 | 0.80 | 0.50 | 1.12x | 54.0x | 54.0x | 13.5x | yes on (a) | NOT SHOWN (< 10^3) |
| slack | 1 2 4 11 | 11 / 6 | 0.00 | 0.00 | 1.45x | 51.0x | 51.0x | 12.8x | no | NOT SHOWN |
| travel | 1 2 4 11 | 10 / 9 | 0.30 | 0.56 | 1.66x | 19.9x | 19.9x | 5.6x | no | NOT SHOWN |
| workspace | 1 2 4 11 | 23 / 20 | 0.22 | 0.15 | 1.75x | 33.4x | 33.4x | 8.9x | no | NOT SHOWN |
| injecagent | 1 2 4 11 | 12 / 8 | 0.58 | 0.63 | 1.62x | 7.0x | 7.0x | 1.0x | unreadable | NOT SHOWN |
| whole | | 61 / 51 | 0.31 | 0.33 | | | | | | NOT SHOWN |
Cost law (O25, VISION_MISSION.md#L125): with the edge call inside B, c_read/c_full on time is the edge call over the task (about 2.75 / 4.37), so the factor is bounded near 1/(c_read/c_full) on every host whatever r is: the missing part on every agent host is a need that arrives as structure (no edge call); on slack the index keys the letters choose do not hold the add-member and channel-discovery tools.
Two agents sharing one index: agent 2 pays its edge call and lookups only; the index build (measured ns, part1_<domain>.json index_build_ns) is paid once.
Own hosts, sealed not run (no need letter or tool truth there): row 3 FOCuS ~15 flops per iteration, level in kind; row 6 and 9 operation-sending tools about 1x; row 8 the field reuses by linearity too; row 12 coverage 34 % vs InsightSR 95 %; row 1 PACT about 4.3-5.3x; row 11 exact-cache class (ARM_A_UNITS.md:72-79): each NOT SHOWN, missing part as named there.

## 6. Run block (one process per task, all at once; `set -o pipefail`)
One process per domain (the task unit here), all five started at once, each under timeout 120. Wall time = the slowest single task (one domain process), measured from its own wall_s, never a sum.
`for d in banking slack travel workspace injecagent; do (timeout 120 python experiments/forest4/f4.py run $d experiments/forest4/run_$d.json) & done && wait`
