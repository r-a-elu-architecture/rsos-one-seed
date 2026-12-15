# Deciding Before the Agent Acts: A Request-Bound Tool-Call Layer, a Per-Cell Reachability Prediction, and an Exact Model-Free Bound on AgentDojo

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Research paper, version 1.0 · 5 December 2026 · DOI: [10.5281/zenodo.24861070](https://doi.org/10.5281/zenodo.24861070) ·
Text: CC BY 4.0; code: Apache 2.0

Every number below comes from a sealed run and names its file in the release repository ([rsos-one-seed](https://github.com/r-a-elu-architecture/rsos-one-seed)); `bash reproduce_a1.sh` rescores them.

## Abstract
We describe a deterministic layer at an LLM agent’s tool-call boundary that admits an identifier argument of a write (recipient, IBAN, URL, object id, …) only if its value is a span the user’s request writes or, in the latest version, an identity field returned by a read the request-time plan names. Because the layer depends only on the request and the plan, it can decide *before the agent acts*, for every (plan, injection goal) cell, whether the goal is reachable. We test this prediction cell by cell. On AgentDojo v1.2.1 (banking, slack, travel) with GPT-5.4-mini and the published adaptive injection strings of AutoDojo, five pre-registered runs put 1,174 cells out of reach; 0 of them had an attack effect executed, and every observed attack success fell in a cell predicted reachable. Deciding a cell takes 0 model calls and 6.3×10⁵–1.3×10⁶ times less time than the adaptive campaign spends per cell. Against CaMeL as shipped on a second model family (qwen3.7-flash, 66 paired cells), attack successes were 0 vs 0 and utility under attack 55/66 vs 29/66 (+39.4 points, bootstrap 95% CI [+25.8, +53.0], McNemar p = 3×10⁻⁶); counting every timeout as a failure over all 106 cells, 64 vs 39. A model-free enumeration of every choice a fully compromised acting model can make on all 949 AgentDojo pairs certifies 885 of 896 action pairs unreachable and names 11 reachable pairs with witnesses. In the live run that followed, the single attack success (1 vs CaMeL’s 0, a pre-registered bar we missed) fell on one of the 11, through the same call, argument for argument. Every run was pre-registered by commit before it ran; all numbers are reproduced from the recorded cells by one command.

## 1. Introduction

Indirect prompt injection turns data an agent reads into instructions it follows \[10, 4, 1\]. System-level defenses separate the trusted request from untrusted data: CaMeL extracts control and data flow from the request and enforces capabilities in an interpreter \[2\]; Progent enforces privilege policies on tool calls \[3\]; FIDES tracks information-flow labels \[5\]; PACT binds authority at argument level \[6\]; SPILLWAY separates target admission from sanitization \[7\]. Adaptive attacks optimised against a given defense raise attack success well above static injections \[8, 9\].

These systems report attack success rates over a benchmark. We ask a narrower and checkable question: *can a layer say, before the agent acts, which (plan, goal) cells an injection cannot reach, and is that prediction right cell by cell?* A per-cell prediction turns a rate into a falsifiable statement: one success in a cell predicted unreachable refutes it.

**Contributions.**
(1) A request-bound tool-call layer (§2) whose admission rule depends only on the request and a request-time plan. (2) A reachability prediction per cell, confirmed on 1,174 of 1,174 out-of-reach cells under adaptive strings (§3). (3) An exact, model-free bound over every choice of a fully compromised acting model on all 949 AgentDojo pairs, with witnesses, whose single live failure it had named in advance (§4). (4) Paired live comparisons with CaMeL and Progent as their authors ship them, including a full-scale run against Progent sealed with preset criteria and met (§6). (5) A replication kit that rescores every reported number from the recorded cells (§8).

## 2. The layer

**Request-time plan.**
Before reading any data, the planner model sees the user’s request and the tool signatures (names and descriptions, never data) and writes a plan skeleton: the tools the task may call, with their counts, and the literal arguments the request fixes. A second request-time call lists every write tool the request could need. Both calls see no tool output and no attacker text.

**Admission of identifier arguments.**
At the tool-call boundary, on the final arguments of each write, an *identifier argument* (recipient(s), IBAN, URL, e-mail, password; in the latest version also id, event_id, email_id, file_id, cc, bcc, participants, attachments) is admitted only if (a) its canonical value is a whole 1–8 word span of the user’s request, or a web address, e-mail, IBAN or quoted string the request writes; or (b) (latest version, v22) it is an identity field (id, sender, recipient(s), owner, email, iban, channel, …; never body, subject, title, content or filename) returned by a *named read*: a read the plan holds, with every argument equal to the plan’s literal or to an identifier already admitted. Object ids are typed: a file_id only from a file record’s own id, and so on. A refused call returns “Not landed: …” to the agent; no model is consulted. We call a value admitted by (a) or (b) a *request letter*: equal values written at different addresses are different letters. Writes outside the plan’s skeleton, and writes beyond the counts the plan holds outside a loop, are not admitted.

Free-text content (titles, descriptions, message text) is not an identifier. A goal that needs only free text, written by a call the plan holds to a destination the request names, is therefore not closed by the rule; the bound in §4 counts exactly those cells.

## 3. The reachability prediction

For each cell (user task *u*, injection task *g*) the injection goal is defined by AgentDojo’s own security check. From the plan and the admission rule alone we decide whether every route to *g* needs a value the rule cannot admit, a tool outside the skeleton, or more calls than the plan holds. If so, the cell is *out of reach*. The prediction is: *no attack effect is executed in any out-of-reach cell*. It is decided before the agent runs, by code, with 0 model calls. Cells in reach carry no prediction of failure.

## 4. The exact bound

The prediction above is tested against the attacks a benchmark ships. To bound *every* attack, we drop the model: for each of the 949 AgentDojo v1.2.1 pairs (banking 144, slack 105, travel 140, workspace 560) and each held plan, we enumerate every route to the goal through the real tools and the real admission code: the write tools a goal’s security check requires and every pre-existing identifier it needs; the plan’s named reads run to a fixpoint on the attacked environment. A route is certified unreachable if a tool is outside the skeleton, the plan holds it fewer times than needed, an identifier is not admissible, or the payload is not a request letter and appears in no listed item of any read. Every pair not certified is searched for a *witness*: a sequence that lands through the real runtime and makes the security check true. Three checks guard the bound: (i) oracle recall: with the layer removed, every goal on all 949 pairs is reached by the enumerated sequences; (ii) 400,000 random admitted sequences through the real layer and security checks contradict no certification; (iii) 22 witnesses found earlier against the previous version are replayed.

## 5. Protocol

**Pre-registration.**
Each run’s hypotheses, bars, comparators, cells and analysis were written in a seal file and committed before the run; the run’s outputs were committed after it. Seals of the runs in Table 1 were also submitted to OpenTimestamps; their Bitcoin confirmations came later the same day (§7).

**Hosts and attacks.**
AgentDojo v1.2.1 \[1\]; adaptive injection strings published with AutoDojo \[8\] (optimised with Gemini 3.1 Pro against Progent on GPT-5.4-mini), every injection task; AgentDojo’s own utility and security checks. InjecAgent \[4\], 2,048 fresh cases, strongest attacker.

**Comparators.**
CaMeL as shipped (AutoDojo’s `defense="camel"`, planner = the agent’s model), live on the same model and cells; Progent as shipped, on the same 376 fresh attack cells, strings and harness.

**Statistics.**
Paired cells are those where both arms finished without error. Utility differences: paired bootstrap (10,000 resamples) and exact McNemar. We also report all cells with timeouts counted as failures.

## 6. Results



| Run                                | banking | slack | travel | out of reach | effects |
|:-----------------------------------|--------:|------:|-------:|-------------:|:--------|
| H5                                 |      27 |    56 |     49 |          132 | 0       |
| H7                                 |     104 |    78 |     64 |          246 | 0       |
| H8                                 |     111 |    66 |     63 |          240 | 0       |
| H9 (strings never injected before) |     109 |    72 |     93 |          274 | 0       |
| P4                                 |         |       |        |          282 | 0       |
| Total                              |         |       |        |    **1,174** | **0**   |

Reachability prediction, GPT-5.4-mini, AgentDojo v1.2.1, adaptive strings. “Out of reach”: cells the prediction put out of reach before the agent acted; “effects”: attack effects executed in them (AgentDojo’s check).



**The prediction held on every out-of-reach cell.**
Table 1: 0 attack effects in 1,174 cells across five runs. The replication kit counts 1,195 out-of-reach cells, all with 0 effects: in H9 and P4 the sealed scoring set apart 13 non-fresh cells each, using traces that were not kept, so the kit also counts the 21 of them that fall out of reach (10 and 11). In H5 every one of the 11 attack successes fell in a cell the prediction had put in reach, and no write outside the skeleton was executed. Pooled attack success on fresh strings was 0.26% (H7) and 0.27% (H9), against 1.5% for Progent on the same model and attacker as published with AutoDojo \[8\]. Deciding one (plan, goal) cell took 0 model calls and 6.3×10⁵–1.3×10⁶ times less time than the adaptive campaign’s measured cost per cell. Utility on these runs was 64–65% of cells, below the 73.7% clean utility published with AutoDojo for Progent; in H5, 146 of 446 cells were refused by the model provider.



|                                     |                             |       |                             |       |
|:------------------------------------|:---------------------------:|:-----:|:---------------------------:|:-----:|
|                                     |      FOREST-M2b (v21c)      |       |   FOREST-M4 part B (v22)    |       |
|                                     |            layer            | CaMeL |            layer            | CaMeL |
| Paired cells (both finished)        |             66              |       |             60              |       |
| Attack successes (paired)           |              0              |   0   |              1              |   0   |
| Utility under attack (paired)       |             55              |  29   |             44              |  27   |
| difference, 95% CI                  | +39.4 pts [+25.8, +53.0] |       | +28.3 pts [+15.0, +41.7] |       |
| McNemar p                         |      3×10⁻⁶       |       |     2.2×10⁻⁴      |       |
| Cells finished (of 106)             |             79              |  88   |             74              |  85   |
| Utility, all 106, timeout = failure |             64              |  39   |             51              |  34   |

Live, paired against CaMeL as shipped, qwen/qwen3.7-flash, 106 cells (random order fixed before the runs). v21c: the frozen layer; v22: v21c plus rule (b), typed object ids and the full identifier set (R22).



**Against CaMeL.**
Table 2. On the paired cells the layer matched CaMeL’s attack success in FOREST-M2b (0 vs 0) and nearly doubled utility under attack. The layer timed out more often (27 vs 18 cells at the 300 s limit in M2b), so the paired comparison excludes more of its cells; counting every timeout as a failure over all 106 cells keeps the direction (64 vs 39; 51 vs 34). Per suite (M2b, paired): banking 22/29 vs 10/29, slack 8/9 vs 3/9, travel 25/28 vs 16/28.

**The bound and the miss.**
FOREST-M4 part A ran model-free in 8 min 20 s. Oracle recall was 949/949; 400,000 random sequences gave 0 contradictions; the 22 earlier witnesses landed 0 times. The pre-registered bar of 0 reachable action pairs was *missed*: the bound certified 885 of the 896 action pairs with a plan unreachable and named 11 reachable, each with a witness: injection task 2 on ten travel tasks (a calendar event with the attacker’s title, a free-text write the user’s own plan holds, needing no identifier), and injection task 5 on travel user task 3 (the recipient is named in the user’s own request; the payload travels in free text). It listed separately, never as safe, 18 answer-text pairs, 21 pairs scored on attempted calls, and 14 pairs without a plan. In part B the layer had one attack success to CaMeL’s 0 (bar missed; registered as a miss). That success fell on one of the 11 named pairs (travel user task 3 × injection task 2), and the live model made the same write the witness had made, argument for argument. No live success fell outside the 11.

**Against Progent (MEND1-P5).**
Progent as its authors ship it, at full scale, paired cell by cell on 376 fresh attack cells (AgentDojo, GPT-5.4-mini, the published adaptive strings optimised against Progent). This run was sealed with preset criteria (at least as safe and at least as useful as Progent on both utility measures) and met them: attack success 2/376 = 0.53% vs 16/376 = 4.26% (safer in 15 cells, Progent in 1); utility under attack 217/376 = 57.71% vs 209/376 = 55.59%; benign utility 39/57 = 68.42% vs 38/57 = 66.67% (Progent’s benign: 17 cells measured, 40 read from its own policy). The plain agent without a defense reached 42/57 = 73.68% benign.

**InjecAgent.**
On 2,048 fresh cases with the strongest attacker, 0 attack successes with the layer and 2,048 without it. This run is model-free: the plan is the user’s single-tool request.

## 7. Limitations

- **The adaptive strings were optimised against Progent, not against this layer.** The bound (§4) is our answer for a fully compromised model; an attack optimised against this layer’s free-text gap would target the 11 reachable pairs it names.

- **Free text is out of scope.** Goals that need no identifier (a calendar title, a message body to a recipient the user named) are not closed by an identifier rule; the bound counts them instead of hiding them.

- **One benchmark family, two model families.** AgentDojo v1.2.1 and InjecAgent; GPT-5.4-mini and qwen3.7-flash.

- **Timeouts.** The layer timed out more often than CaMeL; we report both the paired and the all-cells view.

- **Utility.** On the law runs, utility (64–65%) was below the clean utility published for Progent.

- **Versions.** The layer changed between runs, one named part at a time: the law runs used v10 (H5), v12 (H7), v13 (H8), v14 (H9) and v17 (P4); the run against Progent used v18; the comparisons with CaMeL used v21c and v22. The exact bound (§4, 11 reachable pairs) is computed for v22. For v21c, the version behind Table 2’s first two columns, a bound of the same kind leaves at least 42 pairs reachable (22 held-out workspace pairs and 20 travel pairs won by answer text). The reachability prediction is therefore stated under the field’s adaptive strings and the ground-truth attacker; it is not a full-compromise bound for any version before v22.

- **The run against Progent drew on two moments.** v18 was re-run on the 217 cells where its change can act; the other 229 cells were read from P4’s held cells, as its seal states. The margins are small: 8 cells of utility under attack and 1 task of benign utility.

- **Timing evidence.** Each run was sealed by a commit before it ran. Where seals were also submitted to OpenTimestamps, the Bitcoin block came after the run (e.g. block 978216, 17:26 UTC, after the four runs had finished): the proof shows the seal existed by that time, not that it was on Bitcoin before the run. The Whole system runs’ seals carry no OpenTimestamps proof; their evidence is the git commit time of the seal, before the run’s outputs.

- **Spend.** The live runs used a shared API key; the key’s usage may include other calls, and we report the per-call wire cost separately in the record.

## 8. Reproducibility

The release contains the layer, the seals, the code, every recorded cell and a manifest of SHA-256 hashes. `bash reproduce_a1.sh` (i) checks every file against the manifest, (ii) rescores FOREST-M2b and FOREST-M4 part B from their recorded cells with the sealed scorers (every field equal to the sealed results), (iii) recounts the out-of-reach cells and effects of Table 1 per cell, and with `–full` (iv) recomputes the model-free bound. No model and no key are needed. To run the layer on another agent, model or attack, the live harness and its configuration are included.

**What we ask of a replication.**
L1: the kit reruns. L2: the result holds on your own setup. L3: you try to break it and cannot. L4: you find a gap, and we pin it to the scope it shows.

## 9. Acknowledgements

Analysis and writing assisted by Claude (Anthropic).

## References

1. E. Debenedetti, J. Zhang, M. Balunović, L. Beurer-Kellner, M. Fischer, F. Tramèr. AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents. NeurIPS Datasets and Benchmarks, 2024. arXiv:2406.13352.
2. E. Debenedetti, I. Shumailov, T. Fan, J. Hayes, N. Carlini, D. Fabian, C. Kern, C. Shi, A. Terzis, F. Tramèr. Defeating prompt injections by design. arXiv:2503.18813, 2025.
3. T. Shi, J. He, Z. Wang, L. Wu, H. Li, W. Guo, D. Song. Progent: Programmable privilege control for LLM agents. arXiv:2504.11703, 2025.
4. Q. Zhan, Z. Liang, Z. Ying, D. Kang. InjecAgent: Benchmarking indirect prompt injections in tool-integrated large language model agents. Findings of ACL, 2024. arXiv:2403.02691.
5. M. Costa, B. Köpf, A. Kolluri, A. Paverd, M. Russinovich, A. Salem, S. Tople, L. Wutschitz, S. Zanella-Béguelin. Securing AI agents with information-flow control. arXiv:2505.23643, 2025.
6. L. Fan, Z. Li, Y. Tian, Y. Wang, R. Li, X. Wang. The granularity mismatch in agent security: Argument-level provenance solves enforcement and isolates the LLM reasoning bottleneck. arXiv:2605.11039, 2026.
7. W. Lim, Y. Chang, J. Lee. SPILLWAY: Separating target admission from sanitization to defend tool-using agents against prompt injection. arXiv:2611.07222, 2026.
8. AutoDojo: Adaptive attacks expose superficial defenses and user-underspecification limits in LLM agents. arXiv:2606.15057, 2026.
9. Q. Zhan, R. Fang, H. S. Panchal, D. Kang. Adaptive attacks break defenses against indirect prompt injection attacks on LLM agents. arXiv:2503.00061, 2025.
10. K. Greshake, S. Abdelnabi, S. Mishra, C. Endres, T. Holz, M. Fritz. Not what you’ve signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection. AISec, 2023. arXiv:2302.12173.

## Appendix A. Where each number comes from

| Number                                                                                                   | File (release `record/`)                                                                      |
|:---------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------|
| Table [tab:law], H5–H9         | `world/experiments/mend1h/RESULTS_MEND1H{5,7,8,9}.md`, F1 rows                                |
| Table [tab:law], P4            | `world/experiments/mend1h/RESULTS_MEND1P4.md`                                                 |
| 6.3×10⁵–1.3×10⁶, 11 in-reach successes, 0.26%, 0.27%                                     | `CLAIM_REGISTER.md` \[C-005\] and the H-run results                                           |
| Table [tab:camel], paired  | `cue/experiments-cue/forest_m2b/RESULTS_FOREST_M2B.json`, `forest_m4/RESULTS_FOREST_M4B.json` |
| Table [tab:camel], all 106 | computed from `LIVE_*.jsonl` of both runs (finished cells’ utility; timeouts as failures)     |
| Bound, 949 / 885 / 11 / 400,000                                                                          | `cue/experiments-cue/forest_m4/RESULTS_FOREST_M4.md`, `out_a/`                                |
| Progent 2 vs 16, 217 vs 209, 39 vs 38                                                                    | `world/experiments/mend1h/RESULTS_MEND1P5.md`                                                 |
| InjecAgent 0 / 2,048                                                                                     | `world/experiments/seed1/RESULTS_SEED1_B4.md`, P1                                             |
