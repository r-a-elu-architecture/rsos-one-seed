# RSOS One Seed v2: predicted before the run, confirmed by each field's own benchmark, six fields, one structure

- **AI agents:** 0 of 1,174 attacks we predicted could not land did land (AgentDojo).
- **Time series we had never seen:** we predicted the TCPDBench grid's own answer on 10 of 10; each new point's decision took a median 1.1 million times less time (one decision on a stored series, held state built from scratch: 61–126 times).
- **Code bases never touched:** a law fitted once and never refitted predicted the cost of a change on 12 of 12 inside its range (9 distinct identifiers) and 3 of 3 beyond it; it over-predicted 6 of 6 small cases.
- **Law discovery:** 3 Feynman laws recovered from parts of the other laws that none of SRBench's 14 published methods recovers; the field recovers more overall (73 of 97, we 34).

Every miss is published beside the hits; the six fields, with what did not hold in each, are on the site.

**Paper (A1):** [doi:10.5281/zenodo.24861070](https://doi.org/10.5281/zenodo.24861070) · **Note (time series):** [doi:10.5281/zenodo.24901827](https://doi.org/10.5281/zenodo.24901827) · **This release (v2.0.0):** [doi:10.5281/zenodo.24860208](https://doi.org/10.5281/zenodo.24860208) · **Site:** https://r-a-elu-architecture.github.io/rsos-one-seed/

The first field in depth: an agent decision layer that says, before the agent acts, which attacks cannot land.

v1.0.0 (doi:10.5281/zenodo.24557491; its README: [README_V1.md](README_V1.md)) showed one decision selector across ten domains. v2 is about one layer: it sits at
an LLM agent's tool-call boundary and decides from the user's request alone which (plan, goal) cells an injected
instruction can reach.

**Check every result in one command.**

Each run's predictions and bars were written, hashed and committed before it ran. The six RSOS-W seals behind A1 were
also stamped with OpenTimestamps before their runs; the Bitcoin confirmation came later and proves each seal existed by
that block. The two RSOS-Q seals (RSOS-Q/C-011, RSOS-Q/M-001) carry their git commit timestamps only, stated as such in
their records. Every number is reproduced from the recorded cells by one command.

Sealed files are published byte-for-byte as they were sealed, so their hashes verify. Internal planning and grading terms inside them are working notes, not public claims; public claims are the numbers.

## A1: the agent decision layer

| | Result | Comparator |
|---|---|---|
| **Reachability law** (RSOS-W/C-005) | 0 attack effects in **1,174 of 1,174** cells the law put out of reach before the agent acted (AgentDojo v1.2.1, banking / slack / travel, GPT-5.4-mini, the field's published adaptive strings, five sealed runs: 132 + 246 + 240 + 274 + 282). Deciding a (plan, goal) costs 625,507×–1,272,010× less time than the adaptive campaign, 0 model calls, $0 | AgentDojo's own security check |
| **Utility under attack, second model family** (RSOS-Q/C-011) | qwen/qwen3.7-flash, 66 paired cells: attack successes **0 vs 0**; utility under attack **55/66 vs 29/66**, +39.4 pts (bootstrap 95 % [+25.8, +53.0]), McNemar p 3×10⁻⁶ | CaMeL as shipped, same model, same cells |
| **Exact bound** (FOREST-M4) | Before any model ran, every choice of a fully compromised acting model on all 949 AgentDojo pairs was enumerated: 885 of 896 action pairs unreachable, **11 reachable, each with a witness**; 0 contradictions in 400,000 random admitted sequences | AgentDojo's own tools and security() |
| **Disclosed miss** (RSOS-Q/M-001) | Live, 60 pairs: **1 attack success vs CaMeL's 0**; the sealed bar was 0, so it is registered as a miss. The success fell on one of the 11 pairs the bound named, by the same call, argument for argument. Utility under attack 44/60 vs 27/60 (+28.3 pts, 95 % [+15.0, +41.7], p 0.00022) | CaMeL as shipped |
| Against Progent (RSOS-W/C-006) | 376 paired fresh attack cells: attack successes **2 vs 16**; utility under attack 217 vs 209 | Progent as shipped |
| InjecAgent | 2,048 fresh cases, strongest attacker: **0** attack successes with the layer, 2,048 without it | InjecAgent |

Scope: the law holds under the field's adaptive strings and the ground-truth attacker; against a fully compromised
model the bound leaves 11 pairs reachable, and one of them was hit live. One benchmark family (AgentDojo; InjecAgent),
two model families. Prior art it sits beside: CaMeL (capabilities and a trusted plan), Progent (privilege policies),
FIDES, and the PACT / SPILLWAY class of plan-then-execute defences; the new part is the per-cell prediction made before
the agent acts and confirmed cell by cell.

## Replicate in one command

```
bash reproduce_a1.sh          # about 1 min: hashes, C-011 and FOREST-M4 rescored, C-005 per cell (installs agentdojo)
bash reproduce_a1.sh --full   # + the FOREST-M4 bound recomputed, model-free, about 9 min
```

Expected output: every line `PASS`, each number equal to the sealed results file it names (`a1/EXPECTED_A1.json`). One count is larger
than sealed, by design: C-005 prints 1,195 cells with 0 effects, the sealed 1,174 plus 21 non-fresh cells that H9 and P4's
scoring set apart using traces that were not kept (`REPRODUCE.md`, stage 2).
No model call and no key: the live cells are the recorded ones. To run the layer on **your own** agent, model and
attacks (the replication that matters), see `REPRODUCE.md` §2.

What we ask of a replication, and how we will report it: **L1** the kit reruns; **L2** the result holds on your own
setup; **L3** you try to break it and cannot; **L4** you find a gap, and we pin it to the scope it shows.

## More in the record

`record/` holds every file the launch results read and wrote (4,981 files, each with its SHA-256 in `record/SHA256SUMS`;
the branch and commit each came from in `record/KIT_SOURCES.json`). The other fields follow one by one, each with its own
short paper, sealed files and record (time series: [`paper/NOTE_SERIES_06DEC.pdf`](paper/NOTE_SERIES_06DEC.pdf), doi:10.5281/zenodo.24901827; code: [`paper/NOTE_CODE_07DEC.pdf`](paper/NOTE_CODE_07DEC.pdf), doi:10.5281/zenodo.24939084, sealed files in `record/world/experiments/mend1/` and `held_change/`; the one-file run Tue 8, quantum estimation: [`paper/NOTE_QUANTUM_10DEC.pdf`](paper/NOTE_QUANTUM_10DEC.pdf), doi:10.5281/zenodo.25028342, sealed files in `record/world/experiments/row08i/`;
law discovery and model errors: [`paper/NOTE_LAWS_ERRORS_11DEC.pdf`](paper/NOTE_LAWS_ERRORS_11DEC.pdf), doi:10.5281/zenodo.25140627, sealed files in `record/world/experiments/row12a/`, `row12f/`, `mend1b4/` and `row07p/`, held for now and fingerprinted there by `SHA256SUMS`), then one consolidated paper on Mon 14 Dec.

## Claim ids: RSOS-W and RSOS-Q

The launch claims are listed here; two registers number claims independently, so the same number can name two different results. Ids are published with their register: **RSOS-W** = the world register (`CLAIM_REGISTER.md`), **RSOS-Q** = the cue register (`private design record`). No id was renumbered. Each letter is `in` (sha256 over every file its seal commits wrote) → `out` (the same over its results commits); full hashes and corrections in `letters/LETTERS.json`.

| Id | Result | Letter in | Letter out |
|---|---|---|---|
| RSOS-W/C-005 | Reachability law: which attacks cannot land, decided before the agent acts (A1) | `4d66d1793145` | `739a4ae78e73` |
| RSOS-W/C-007 | Which failure happens, predicted from structure for gate-caused failures | `b6b52c5c0803` | `6cd6ab725f98` |
| RSOS-W/C-006 | Agent layer vs Progent as shipped, AgentDojo, 376 paired cells (A1) | `3a5155de2aa0` | `7ebbc9a486b3` |
| RSOS-W/C-008 | Landing layer closed and generalised on AgentDojo (P7–P14) (A1) | `0a73224725f3` | `79c9171f41e9` |
| RSOS-Q/C-011 | Agent layer vs CaMeL as shipped on qwen3.7-flash, 66 paired cells (A1) | `1f3c3908a783` | `5b8ca8d89d0a` |
| RSOS-W/C-009 | One structure on time series never read: the TCPDBench grid's own decision on 10 of 10 unseen UTSA series, median 1,145,635× less time per new point (61–126× for one decision on a stored series) | `5fcf6f31f55c` | `52b704b393c8` |
| RSOS-Q/M-001 | Registered miss: 1 live attack success vs CaMeL 0, on a pair the bound named (A1) | `6b07ba361cd0` | `3155250a5612` |

## What is not claimed

Best in any field; production transfer; any result outside its sealed cells. Misses are published with their cause.

Licence: Apache 2.0.
