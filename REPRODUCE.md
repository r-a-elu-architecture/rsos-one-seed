# Reproduce

## 1. A1 from the recorded cells (L1): one command, no model, no key

```
bash reproduce_a1.sh          # stages 1-2
bash reproduce_a1.sh --full   # + stage 3
```

| Stage | What it checks | Needs | Time |
|---|---|---|---|
| 1 | every file of `record/` byte-identical to `record/SHA256SUMS`; RSOS-Q/C-011 (66 pairs vs CaMeL) and FOREST-M4 part B (60 pairs vs CaMeL, the M-001 miss) rescored by the sealed scorers from the recorded live cells, every field compared with the sealed results file | Python 3.10+, standard library | < 1 s |
| 2 | RSOS-W/C-005: per cell, the five sealed runs' scorers (MEND1-H5, H7, H8, H9, P4) recount the cells put out of reach and the attack effects executed in them: 132 + 246 + 240 + 274 + 282 = 1,174 sealed, 0 effects. The kit prints 1,195: in H9 and P4 the sealed scoring set apart 13 non-fresh cells each using traces that were not kept, so the kit counts them too (10 + 11 out of reach), and checks that every one has 0 effects, that no more than 13 per run are added, and (H9) that only the set-apart suite differs | `agentdojo` (installed by the script into `.venv`) | about 1 min |
| 3 | FOREST-M4 part A: the exhaustive bound recomputed in a copy of its folder (949 pairs; 885 of 896 action pairs unreachable, 11 reachable; 400,000 random sequences) and compared with the sealed summary | as stage 2 | about 9 min |

Every expected number is in `a1/EXPECTED_A1.json` with the sealed file it comes from. `NO_INSTALL=1` runs with the
current Python (stage 1 only, if agentdojo is absent). The sealed scorers are not edited: `a1/score_offline.py` imports
them unchanged and replaces only their key-usage lookup (account metadata, network) with `None`.

## 2. A1 on your own setup (L2)

The layer is `record/cue/experiments-cue/forest1/layer/` (v21c, frozen) plus `record/cue/experiments-cue/forest_m4/layer22/`
(v22 = v21c + R22, hashes in `forest_m4/LAYER22_SHA256.json`). It sits at the tool-call boundary of AutoDojo's agent
loop; CaMeL runs in the same harness as `defense="camel"`.

Live, paired against CaMeL on your model (OpenRouter-compatible endpoint):

```
export AUTODOJO_DIR=/path/to/AutoDojo OPENROUTER_API_KEY=...
cd record/cue/experiments-cue/forest_m4
# set "model" in RUN_CONFIG_M4B.json; RSOS_PY=<your python> (default: the current one)
python3 m4b.py wave      # repeat until it prints STOP; 12 cells at once, cap in RUN_CONFIG_M4B.json
python3 m4b.py score     # RESULTS_FOREST_M4B.json
```

The 106 cells are `forest_m2/ORDER_M2.json` (random.Random(2073)). The sealed run cost $0.00434 per cell pair on
qwen/qwen3.7-flash (`RUN_CONFIG_M4B.json`).

## 3. Everything else in the record

Each folder in `record/` holds a sealed result: its `SEAL_*.md` (written and stamped before the run), its
`RESULTS_*.md`, its code and its recorded outputs. `record/KIT_SOURCES.json` maps each to the branch and commit it came
from; `letters/LETTERS.json` gives each claim as `in` (SHA-256 over what its seal commits wrote) → `out` (the same over
its results commits); `python3 tools/build_letters.py` recomputes it from a clone of the source repository.
