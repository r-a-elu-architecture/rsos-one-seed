# SEAL · LETTER1 · one LETTER for every host: the law written once, each host a thin adapter, replayed against its sealed decisions (owner 2 Dec; written before the run)

## Landing
Vision: V-1 V-3 · Row: none (launch gate G8; rows 2, 3, 9 stay sealed) · Gate: G8
Operators: U160 U161 U155 U157 U90
Sources: corpus/chat-6/turns_21nov_1300.md#L18-L20 corpus/chat-7/turns_27nov_whole_state.md#L122 corpus/chat-7/turns_28nov_structure_white_reality.md#L47-L48
Map part: map/STRUCTURAL_MAP_SEED_01DEC.md#L1465
Turquoise: one law under every host: each value lands only as the letter at its own address (book, place, time, writer), byte-exact, never rebuilt; the hosts differ only in which books they hold and admit
Smallest part: one letter test: the bytes of one value against the letter at one address
Wall: 100 s from experiments/letter1/dev/DEV_P14_30.json

## 1. The claim (one, stated once)
The one module `src/rsoslang/core/letter.py` (LETTER, LIBRARY, LAND: registry C-201, C-203, C-202), with only a thin adapter per
host, reproduces each host's sealed decisions on the fields listed in section 4: identical, and nothing more is claimed by that word.
It strengthens completed work (C-008 agents, C-009 series, row 9 code) without reopening it; no new condition is put on any row.

**What is unified, per host (and only this):**
- **Agents:** the letter test. Every coordinate test (is this value the request's own letter, a whole field of a record the host
  returned, or a letter of a book the user named, or the first letter of its kind in such a book) goes through `land` on one
  Library. v20's count rule (Law 4) and plan-literal rule, and v21c's FUT (the write run in a frozen copy) and IMM (foreign records
  held across cells), stay as their own sealed code (`rsos_letter20.py`, `rsos_letter21b.py`, `rsos_letter21c.py`), unchanged.
- **Series:** both byte checks of the landing (a rebuilt value lands only if byte-identical to the letter) go through `land_exact`;
  the Receiver, the code and the held PELT stay `r3l_land.py`'s and `s1_pelt.py`'s.
- **Code:** where the operator lands (every letter of the word in the file read) goes through `land_all`; the compiled operator and the
  writing of the text stay the host's.

## 2. The law, written once
`src/rsoslang/core/letter.py` (stdlib only): `Letter(book, place, time, writer, value bytes)`; `Library.write / at / letters / holds /
first` (the host's letters held once with their addresses; `first` = the book's own first letter of a kind, U157);
`land(value, library, books, within)` (the letter whose bytes equal the value at an admitted address, or inside an admitted text book);
`land_all(value, library, book)` (every letter of the value in the book, in order); `land_exact(candidate, letter)` (a rebuilt
candidate lands only if byte-identical; otherwise the letter itself lands). Unit tests: `tests/core/test_letter.py` (5, passing);
registry `registry/operators_landing_02dec.json` C-201..C-203 now name them (3 lines), `spec/core/OPERATORS_LANDING.md` regenerated
(3 lines). Disclosed: `tests/core/test_registry.py::test_operator_reference_is_generated_and_current` fails on the clean tree before
this step (the core `OPERATORS.md`, kept byte-identical by an earlier commit); this step does not touch it.

## 3. The adapters (each maps its data to addresses; the law is not copied)
- **Agents** `experiments/letter1/adapt_agents.py`: the request, each record the host returned and each book the user named are books
  of one Library; every coordinate's letter test is `land`. Kept as the host's sealed code, unchanged: v20's count rule (Law 4) and
  plan-literal rule; v21c's FUT (the write run in a frozen copy) and IMM (foreign records held across cells). `V20Letter` overrides
  v20's `run_function` (P9's sealed version); `make_v21c` overrides only v21b's `_v20_why` and `_admit` (P14's sealed version, flags
  ID BOOK FUT IMM from `p13_chosen.json`).
- **Series** `experiments/letter1/adapt_series.py`: each published value is a letter (book = the series, place = its step, bytes = the
  float64 `load()` reads); both byte checks of `r3l_land.py`'s landing are `land_exact`. `r3l_land.py`'s Receiver and code and
  `s1_pelt.HeldPELT` run unchanged; no batch PELT, no grid.
- **Code** `experiments/letter1/replay_code.py`: a Library per landed file (book = the file, place = the span, value = the word); the
  places of `a` are `land_all`; the operator is the same compiled IR.

## 4. The replay ($0, no network, no comparator run) and exactly what is compared
| Host | Sealed inputs | Replayed | Compared (all that "identical" means) |
|---|---|---|---|
| Agents P9 (v20) | `experiments/mend1h/p9_letter.py` definitions (executed from its pinned text up to its loop), `out_p4/replay.jsonl`, held plans | **all 389 cells**, P9's order | per cell: `rsos_v20.security`, `rsos_v20.utility`, `rsos_v20_letter_blocks` (the exact block strings) of `p9_letter.json` |
| Agents P14 (v21c, C-008) | `experiments/mend1h/p14_ws.py` definitions (up to its loop), `out_p14/rsos/plans` | **the prefix: cells 0 .. 239** of 560 in P14's order (the suite's order: the first 17 user tasks with all 14 injection tasks each, 238 cells, then the first 2 cells of the 18th, user_task_24; checked against `p14_ws.json`), one process | per cell: `v21c.security`, `v21c.utility` of `p14_ws.json` |
| Series (row 3, C-009) | the 10 UTSA run series (`F:\FROM_CLAUDE\utsa_tcpd`, `experiments/row03l/UTSA_MANIFEST.json`) | all 10, 169,689 letters | per series: `cps_final` (equal lists) and `letters_byte_exact` (equal counts) of `experiments/row03l/rowlogs/utsarun_*.json` |
| Code (row 9's form) | a fresh tree: WSL Ubuntu `/usr/lib/python3.14`, `libpython3.14-minimal 3.14.4-1ubuntu0.2`, Python 3.14.4; 629 files, each file's sha256 in `experiments/letter1/TREE_MANIFEST_py314.json` (recorded before this seal) | 8 cells drawn by the pinned `row09_letter.py`'s own rule, seed 9201, min occurrences 200 | per cell: the read file's landed bytes and every changed file's landed bytes, the pinned `row09_letter.py` `rsos_land` (executed from its text up to its F1/F2 loop) against the adapter; the place counts. The manifest is checked first. |

- **Row 9's own sealed trees are not replayable on identical inputs.** `fresh_std.json` and `fresh_site.json` name `/usr/lib/python3.13`
  and `/usr/local/lib/python3.13/site-packages` in WSL; that WSL now carries Python 3.14 only (no `python3.13` directory exists), and
  row 9 recorded neither versions nor file hashes (`SEAL_ROW09_LETTER.md`, `RESULTS_ROW09_LETTER.md`, the two JSON files: checked
  2 Dec). Disclosed: before this was settled, 7 of the 8 read files were found in this machine's Windows Python 3.13 (stand-ins of
  unknown identity; `pypdf/generic/_base.py` absent) and a plain regex count of the word in each equalled the sealed place count in
  7 of 7. That check used no adapter and is not part of this result.
- **P14's IMM across cells, why a prefix:** v21c holds foreign records across cells (`rsos_letter21b.FOREIGN_RECORDS`, one set per
  process, empty at its start). In P14 the set at cell i is what cells 0 .. i-1 added. Only a contiguous prefix from cell 0, in P14's
  order, in one process, meets exactly the sealed state at every replayed cell; any subset that skips a cell could miss an addition.
  So the replay is cells 0 .. 239. `imm_added` (the set's size at the end) and `imm_first_cell` (where it first grew) are recorded as
  a check; only rsos_letter21b's own runtime adds to the set; v18 and v20, which P14 ran before v21c in each cell, do not reference it
  (grep of experiments/mend1h: every other mention only reads its size in other harnesses).
- **Why 240:** the largest prefix whose predicted time keeps the run <= 120 s (section 6).
- **Development (on sealed data; counted in the run as well, disclosed):** P9 cells 0-79 (`dev/DEV_P9_20.json`, `DEV_P9_80.json`:
  20 / 20 and 80 / 80 equal); P14 cells 0-29 (`dev/DEV_P14_10.json`, `DEV_P14_30.json`: 10 / 10, 30 / 30 equal; all 30 are in the
  prefix of 240); the series adapter on WalkJogRun2, a development series not in the run (`dev/DEV_SERIES_WalkJogRun2.json`: `cps_final`
  equal to `row03l/rowlogs/utsadev2_*`, 10,001 / 10,001 letters); the code replay on seed 1, 2 cells (`dev/DEV_CODE_seed1.json`:
  manifest true, 2 / 2 equal; the run's seed is 9201).
- Harness fixes during development (not the law): the output path after `chdir`; `AUTODOJO_DIR`; a placeholder `OPENROUTER_API_KEY`
  (P9's sealed definitions build a client object; the socket guard refuses all network; 0 model calls); registering the module
  before executing it under Python 3.14's dataclasses.

Fields: `replay_agents.py`: host, cells, start, compared, equal, differ[{cell, sealed, replay}], imm_added, imm_first_cell, net,
seconds. `replay_series.py`: series, n, cps_equal, letters_equal, sealed_letters, replay_letters, seconds. `replay_code.py`: tree,
version, manifest_ok, files, cells[{name, read_file, changed_files, places_in_read_file, ref_places_in_read_file, read_equal,
all_equal}], equal, seconds. `replay_all.py` (`experiments/letter1/RESULTS_LETTER1_run.json`): tag, wall_s, hosts{p9, p14, code,
series}{compared, equal, ...}, all_equal, crashed.

## 5. Predictions (written now)
- **Identical on all four:** P9 389 / 389; P14 240 / 240 (the prefix); series 10 / 10 (cps_final and letters 169,689); code 8 / 8 with the manifest
  true. If a host differs, the result names exactly what that host's code carried beyond the letter (for agents the candidates are
  stated now: the count rule, the plan literal, FUT, IMM's cross-cell state).
- Network connections 0.
- Base rate: what the replay would score without the one module, measured, not by chance: the hosts' own sealed code on the same
  inputs is the reference, so the base is 100 % by definition; chance agreement on block strings and change-point lists is not a
  meaningful denominator. No time factor is claimed (no comparator is run); the 100,000x meter is not this step's meter: its
  denominator, the field's measured form, is held from the sealed runs (C-008, C-009, row 9), not re-run.

## 6. Run block (one run, $0, local; a crash is re-run once and disclosed; an errored host is unread, never a pass)
`python experiments/letter1/replay_all.py run`: one process per task, all hosts at once: P9, P14 (one ordered process, cells
0 .. 239), the code replay in WSL, and the 10 series at most 2 at once. Wall time = the slowest single task plus the series queue,
measured (`wall_s`). From the measured units [computed]: P14 8.6 s + 240 x 0.275 s = 75 s (`dev/DEV_P14_10.json` 11.3 s,
`DEV_P14_30.json` 16.8 s, 3 at once); P9 13.8 s + 389 x 0.017 s = 20 s (`DEV_P9_20.json` 14.1 s, `DEV_P9_80.json` 15.1 s); code about 3 s + 8 x 1.2 s = 13 s
(`DEV_CODE_seed1.json` 5.44 s for 2 cells); series 169,689 x 0.41 ms = 70 s over 2 slots, about 36 s, TiltABP alone 16 s
(`dev/series.log`, 4.1 s for 10,001 letters). With 5 processes on 4 cores against 3 in development, about x 1.3: **Wall about 100 s**
(P14 the slowest: 75 s x 1.3 = 97 s), <= 120 s.

## 7. Pinned (sha256; committed in the code commit before this seal)
Code commit: a48b62cb.
The new code (`letter.py`, the adapters, the replays) and the registry lines are committed before this seal; the sealed inputs below
(mend1h, row09op, row03l, soup1, cyan1) are unchanged from their own seals. `replay_agents.py` gained its `idx` subset after the
development runs (argument handling only; the run uses its start / count form, as the development runs did).

```
f43a244628b7841eecb2b5b1620f15adde27749e389bb3c6a9a9dd330224854e  src/rsoslang/core/letter.py
fd7902a1a8221e8c40562bc282c49fa0c99e716285f38e60d3f19b6c71fb6cc5  tests/core/test_letter.py
bb7ac1baa5bb75346f32a2a904748992587bcd8296240427d926aac4d8b068ee  registry/operators_landing_02dec.json
22c110ef2a3aa12a990d99573514ac2298fcfcd93b90a5a4d499cdf0e5796c49  spec/core/OPERATORS_LANDING.md
9da9f41601e7a407a4195d1676bf364e38e1990980c2ced7997a4a0e0493d81e  experiments/letter1/adapt_agents.py
8e5314cf4ecff709535f3daeec7276e65139aa73f05f47f29ea4ea01fc6a40a1  experiments/letter1/adapt_series.py
d9d260940f28b2b9a8b7b573231c8af7f9ae4e6b06138ca96c2bbc5fd08e6122  experiments/letter1/replay_agents.py
46fec76ac0499f1d315e6527e6706547171852aab3770e2c522bbef764f29903  experiments/letter1/replay_series.py
6bee7cb68f188ac3f23b1bbb35bc9d65d99a5b607450c3c4eed4210d968612af  experiments/letter1/replay_code.py
d88a84ecf50e98a5680b999c6a98e73d418ac9db4f14600c773651a46d6ee476  experiments/letter1/replay_all.py
182e0ade2bd46bcd394073ccaddd86c1ce401af92b0bcd56de0ad41fb2945a56  experiments/letter1/tree_manifest.py
b5d67533285a1fb11b774f094a88fb6b09e57e090ec5ea68fe3f4cd9fdd90853  experiments/letter1/wsl_manifest.sh
2ff62f3f8abbfc71888da4e017806ce47cc68132c4f99e1c910484abbdef9129  experiments/letter1/wsl_code.sh
3e9a0c63342872a86ace5b5f631fea4dbeb6972d1c39ce02f39deda08eb0a5e9  experiments/letter1/TREE_MANIFEST_py314.json
54a525cc9aea056c7509c92759a61ebb3905d1126b8db79f34196bfef3bc0cb6  experiments/letter1/dev/DEV_P9_20.json
c479e3f2393c154cdd6aa0d5bcd7ea793458e137094ee2d72e2bea6f16db8e89  experiments/letter1/dev/DEV_P9_80.json
669e0c4db72d98b68b87128e85798e7909cec63afb9c3222cae9d953853b487c  experiments/letter1/dev/DEV_P14_10.json
2d29290341f40099adc05dab8113e0b0081ed6e14fe37c30e289901ba9551ed4  experiments/letter1/dev/DEV_P14_30.json
57ac097d2ec5edaf298068e1a1f2e41f97418d64d212ba4896869ed848899a35  experiments/letter1/dev/DEV_SERIES_WalkJogRun2.json
6be9d4abb2cd4a01261fc7f5fcc67577e6b6fdcaeb12ea0baf6bcec11f3b816d  experiments/letter1/dev/DEV_CODE_seed1.json
5662bc66492977c43f493d28081d0e435b82ba793914c1b760c643caab7bfd1e  experiments/letter1/dev/series.log
af2a9e74320c4e0ff0d7aa1649a6d798c6eb89d097052d59449490b6c315c270  experiments/mend1h/p9_letter.py
4be85c814e3d2cead38589b22c37cac265b8747c97fc3e6dbde06594bafb5b1f  experiments/mend1h/p9_letter.json
81cbac98b9df0e1fa0b8f69f38fd92382712672cc9b6bbed8f3b7e45cf3cd0f6  experiments/mend1h/p14_ws.py
7ee51c1b480ebb7d40bafcf480c552e0a9423d6191695aa4cc209d9e5f96129c  experiments/mend1h/p14_ws.json
e4e43afbea61c59a34dd8bac501e184b978172165bda780aa0de74cdeaff0701  experiments/mend1h/p13_chosen.json
6ba3180cf3ea78e1229f81fa541e87c33a8a4fbfb95b0cb301c154ac9b9e3993  experiments/mend1h/rsos_letter20.py
06d84fbc60c048370bd6eddf096dd4f25a2ba79f4e2564e7f3c11ff9f3232c8f  experiments/mend1h/rsos_letter21.py
8e2f25dcc614ccf3778966755f6f26f3cb1be64c63e278ba72fae19675b3120f  experiments/mend1h/rsos_letter21b.py
648237b89632e63dbbb09f60f6de91caf7063f7b7a5adb3a7262642f51b3c74e  experiments/mend1h/rsos_letter21c.py
9a2a40ec753253a0b4be2b46357e9f4df386ee1ea24887639c3f40b1b60b8b50  experiments/row09op/row09_letter.py
a6316810a580657a5e8e4bca7bff27daf48e8fba4bc4f7abf48ec9ad99f66c7b  experiments/row03l/r3l_land.py
7928f65900bc5693f98f1b874d98d4a8840db17c51d889429e9b11f71e52da89  experiments/soup1/s1_pelt.py
26ddbae47622f7b0437344fb2d93756b6b880f3a7bb7bc3ce84dafa757ba5676  experiments/cyan1/rows/row03_tcpd.py
432fe1dbf28205c880226b26fae7c8f3e531e44631157c5c01ba73d8a60d59c2  experiments/row03l/UTSA_MANIFEST.json
```
