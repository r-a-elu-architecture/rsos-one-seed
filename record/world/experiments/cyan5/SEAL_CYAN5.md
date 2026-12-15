# SEAL_CYAN5 (written by c5_crashfix.ps1, after the stall stop and the rows 7/7d crash re-run, before the fresh draw, 28 Nov 2026)

Instruction: `experiments/cyan5/INSTRUCTION_CYAN5.md` (requirement record).

**Integral:**
- **Held structure:** every row's twin holds its generator; the factor is by construction (L.18).
- **Strongest baseline scanned:** each row's strongest published arm, re-run on the same fresh cells.
- **Chosen:** one assembly on every row: read the whole once at its quark, name the particle as its operator, land at
  the point of need.
- **Exact landing:** the level is read on the worst meter at parity.

## Claim levels (fixed before the draw)
- **Unprecedented:** the beam, at least 1e22 on the worst meter (strongest baseline over exact landing) at parity, on fresh cells, against the
  arm with the least work per meter.
- **Strong:** strongest baseline over exact landing above 1 on every counted meter, at parity.
- **Not shown:** anything else, read as the address the row read (check 18).

## The rows, their cells and their parity (named before the draw)
- **CYAN2/3 rows 1p, 2, 3, 3n, 4, 5, 6, 7, 7d, 8, 11, 12:** the sealed harness and engine, unchanged, through `c5_cyan2.py`
  (flags only).
  - **Fresh cells:** HotpotQA questions 112-117 (offset 100, six per API row); row 5 cells 301 and 302; row 6 seeds
    6301-6303 (two run, by the cap); row 7 and 7d seed 2227 with 30 trials per configuration; row 8 cell 9301.
  - **Seen data (reproduction only, never toward a level):** rows 3, 3n, 4 and 12. Their hosts hold no unseen cells:
    every law of row 12 and every series of rows 3, 3n and 4 was read by an earlier pass.
  - **Parity:** each row's own sealed parity rule.
  - **Smallest complete cycle per row (CYAN5_CAP):** the first n tasks. The row's sealed_n is set to n, so the WHITE is
    charged in full to the cells that run.
  - **Strongest baseline:** each row's sealed strongest arm, re-run on the fresh cells.
- **git (CYAN4 R1, `r1_quark.py`):** pallets/itsdangerous at 672971d.
  - Fresh seeds 19000 + 100k + c, for k in {2, 4, 8} and c = 0..9 (CYAN4's sealed seeds; CYAN4 never ran).
  - Parity: every planted operator named (type and place) in every cell.
  - Strongest baseline: the re-basing bisect, the hash-tree diff, Minsky-Trachtenberg and ddmin. The arm with the least work per
    meter among the arms that name every change counts.
- **macro (CYAN4 R2, `r2_macro.py`):** fresh seeds 21000 + 100b + i, for b in {2, 3} and i = 0..3.
  - Parity: exact landing names at least as many breaks (type, channel, onset within 2 quarters) as Bai-Perron.
- **SQuAD (`r5_select.py`, SELECT inverted on the reader's own representation):** fresh articles 4 and 5.
  - Cells: the first 60 ids of `SEAL_CYAN4_RAG_SAMPLE.json` that the tasks hold.
  - Parity: CYAN3's Law 0 on F1 and EM against the reader and each RAG model.
  - Strongest baseline: the reader on the BM25 paragraph and RAG with provider caching (Gemini 4 Carbon, gpt-oss-120b).

## Meters
- bits, tokens, time and money as each row records them; energy = time x 65 W and money = energy x 0.20 USD/kWh for
  local rows.
- **git:** exact landing bits = 61 x 4k + 160 per cell. Exact landing time includes the host's write-time syndromes. Strongest baseline bits = 160 per id
  or digest crossed, 61 per evaluation.
- **macro:** exact landing bits = 283 numbers x 64 per prefix entry read + 128 per tree node. Strongest baseline bits = the record once (1,212 x 64).
- **The twins:** ceil(log2 N) bits per task (once per session for rows 1p and 6), counted only where strongest baseline sends a
  message.

## Disclosed in the assembly
- All rows run in parallel on this machine's 4 cores, so the time meters of both arms share the cores.
- SQuAD: the particle lands through the reader's own token states, read once per sentence; the landing reads the
  held states of the article (a dot product over them).
- macro: exact landing's statistics reads at T = 200 exceed the record's quarters (CYAN4 check 3, the address read is the score
  profile).

- **The cores' other load:** a process outside this work (pid 17024, `scripts/lia_hf_parquet_frontier.py`, started 19:54:08) shared the 4 cores through development; it was observed running at 22:11:00 and 22:12:51 [measured]. At the seal (22:34:24) it was no longer running [measured]. The fresh draw starts after this line; both arms' time meters in each phase are measured under the same load [measured].
- **Stall re-run (disclosed):** the first development pass of the CYAN2/3 rows block (one pool, 12 workers, started
  22:02:00) stalled. Between 22:11 and 22:18:57, 7 of its 9 live workers gained at most 0.4 CPU-seconds; only row 7's
  writer (pid 16884, +32 s) and one local worker (pid 16976, +2 s) moved [measured]. No API call was recorded after
  22:07:36 [measured]. The API client keeps no retry log; its ledger records only successful calls [measured].
- **API test at 22:23 (one attempt each, through OpenRouter):** gemini-4-carbon OK in 6.74 s, gpt-oss-120b OK in
  0.76 s, llama-4-scout OK in 1.64 s, mistral-small-3.2-24b OK in 0.98 s [measured].
- **The stop:** at 22:24:49 the driver (c5_run.ps1) and the rows block's process tree were stopped, on the owner's
  instruction [measured]. The git, macro and SQuAD development checks had finished (22:06:06, 22:03:38, 22:08:20) and
  are kept [measured].
- **The re-run:** the rows block was re-run once with the same caps: one process per row, one log per row
  (`rowlogs/dev_row*.log`: time, row, phase, step) and a per-row timeout of 300 s. A row still running at its timeout
  is stopped and recorded as stalled with its last logged step; the other rows finish. Ten rows ran to their end
  (22:27:03-22:29:36) [measured].
- **Rows 7 and 7d crashed, then hung (the cause of the stall):** both crashed in their WHITE at 22:27:22-23 with
  `IndexError: too many indices for array` (`rows/c2_row07.py` line 76): the 2 s warm-up held no completed database
  write while 11 other rows and pid 17024 shared the 4 cores [measured]. Their live writer process kept each worker
  alive until the 300 s timeout, so the runner's record reads "stalled"; the crash text is kept with it [measured].
  CYAN2's sealed `c2_run.ps1` runs rows 7 and 7d alone, last; the parallel launch here departed from that placement.
- **The crash fix (crash rule: the environment only, never the method):** rows 7 and 7d are re-run once, alone and in
  sequence after the other rows, in development (`c5_crashfix.ps1`, records `_c5dev_r7`, `_c5dev_r7d`) and in the
  fresh draw (`c5_fresh.ps1`) [measured].
- **A first seal commit (f390ca8)** was written, stamped and committed by `c5_continue.ps1`; its push was rejected
  because the remote held a newer commit (9437252). The remote was merged (c831ef3) and this seal supersedes it
  [measured].
- **The owner's OpenRouter stop rule for development spend** was raised from $8 to $12 (requirement record) [measured].
  The development ledger stood at $7.41 before the re-run [measured].

## Development (one check per row, inside this command)

# DEVELOPMENT TABLE CYAN5 (development cells; every number as it came out [measured])

Meters per row: bits / tokens / time s / energy J / money USD. T = held structure (the twin holds the generator, by construction), B = strongest baseline (the arm with the least work per meter at parity), C = exact landing. Ratios are B over the other arm (above 1: less work than strongest baseline).

| Row | Data | Tasks | T meters | B meters | C meters | C/B | T/B | T/C | Parity | Triangle | Level |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1p | fresh | 16 | 4 / 0 / 2.3e-06 / 0.00015 / 8.31e-12 | 4.07e+05 / 2.4e+04 / 142 / 7.2e+03 / 0.0174 | 1.04e+04 / 5.18e+03 / 115 / 1.55e+03 / 0.0173 | 39.1 / 4.64 / 1.24 / 4.64 / 1.01 | 1.02e+05 / inf / 6.18e+07 / 4.82e+07 / 2.09e+09 | 2.6e+03 / inf / 5e+07 / 1.04e+07 / 2.08e+09 | no | holds | not shown |
| 2 | fresh | 16 | 0 / 0 / 1.9e-06 / 0.000123 / 6.86e-12 | 0 / 2.14e+04 / 529 / 6.43e+03 / 0.0248 | 0 / 1.37e+04 / 136 / 4.11e+03 / 0.0229 | n/a / 1.57 / 3.87 / 1.57 / 1.08 | n/a / inf / 2.78e+08 / 5.2e+07 / 3.62e+09 | n/a / inf / 7.18e+07 / 3.33e+07 / 3.34e+09 | yes | holds | strong |
| 3 | seen | 4 | 0 / 0 / 9e-07 / 5.85e-05 / 3.25e-12 | 0 / 0 / 0.42 / 27.3 / 1.52e-06 | 0 / 0 / 1.82 / 118 / 6.56e-06 | n/a / n/a / 0.231 / 0.231 / 0.231 | n/a / n/a / 4.67e+05 / 4.67e+05 / 4.67e+05 | n/a / n/a / 2.02e+06 / 2.02e+06 / 2.02e+06 | no | holds | reproduction only (seen data) |
| 3n | seen | 1 | 0 / 0 / 4e-07 / 2.6e-05 / 1.44e-12 | 0 / 0 / 1.41 / 91.6 / 5.09e-06 | 0 / 0 / 1.08 / 70.3 / 3.9e-06 | n/a / n/a / 1.3 / 1.3 / 1.3 | n/a / n/a / 3.52e+06 / 3.52e+06 / 3.52e+06 | n/a / n/a / 2.7e+06 / 2.7e+06 / 2.7e+06 | yes | holds | reproduction only (seen data) |
| 4 | seen | 2 | 0 / 0 / 5e-07 / 3.25e-05 / 1.81e-12 | 0 / 0 / 39 / 2.53e+03 / 0.000141 | 0 / 0 / 2.15 / 140 / 7.76e-06 | n/a / n/a / 18.1 / 18.1 / 18.1 | n/a / n/a / 7.8e+07 / 7.8e+07 / 7.8e+07 | n/a / n/a / 4.3e+06 / 4.3e+06 / 4.3e+06 | yes | holds | reproduction only (seen data) |
| 5 | fresh | 2 | 0 / 0 / 5e-07 / 3.25e-05 / 1.81e-12 | 0 / 0 / 9.71 / 631 / 3.51e-05 | 0 / 0 / 92.3 / 6e+03 / 0.000333 | n/a / n/a / 0.105 / 0.105 / 0.105 | n/a / n/a / 1.94e+07 / 1.94e+07 / 1.94e+07 | n/a / n/a / 1.85e+08 / 1.85e+08 / 1.85e+08 | no | holds | not shown |
| 6 | fresh | 2 | 1 / 0 / 6e-07 / 3.9e-05 / 2.17e-12 | 6.21e+03 / 0 / 0.252 / 16.4 / 9.11e-07 | 6.21e+03 / 0 / 1.1 / 71.4 / 3.97e-06 | 1 / n/a / 0.23 / 0.23 / 0.23 | 6.21e+03 / n/a / 4.2e+05 / 4.2e+05 / 4.2e+05 | 6.21e+03 / n/a / 1.83e+06 / 1.83e+06 / 1.83e+06 | yes | holds | not shown |
| 7 | fresh | 3 | 0 / 0 / 9e-07 / 5.85e-05 / 3.25e-12 | 0 / 0 / 0.437 / 28.4 / 1.58e-06 | 0 / 0 / 7.08 / 460 / 2.56e-05 | n/a / n/a / 0.0617 / 0.0617 / 0.0617 | n/a / n/a / 4.86e+05 / 4.86e+05 / 4.86e+05 | n/a / n/a / 7.87e+06 / 7.87e+06 / 7.87e+06 | yes | holds | not shown |
| 7d | fresh | 3 | 0 / 0 / 1.1e-06 / 7.15e-05 / 3.97e-12 | 0 / 0 / 0.422 / 27.4 / 1.52e-06 | 0 / 0 / 6.95 / 452 / 2.51e-05 | n/a / n/a / 0.0607 / 0.0607 / 0.0607 | n/a / n/a / 3.83e+05 / 3.83e+05 / 3.83e+05 | n/a / n/a / 6.32e+06 / 6.32e+06 / 6.32e+06 | yes | holds | not shown |
| 8 | fresh | 1 | 0 / 0 / 5e-07 / 3.25e-05 / 1.81e-12 | 0 / 0 / 1.32e+05 / 8.58e+06 / 0.477 | 0 / 0 / 1.34e+05 / 8.69e+06 / 0.483 | n/a / n/a / 0.988 / 0.988 / 0.988 | n/a / n/a / 2.64e+11 / 2.64e+11 / 2.64e+11 | n/a / n/a / 2.67e+11 / 2.67e+11 / 2.67e+11 | yes | holds | not shown |
| 11 | fresh | 4 | 8 / 0 / 7e-07 / 4.55e-05 / 2.53e-12 | 5.34e+05 / 2.37e+04 / 39.4 / 7.12e+03 / 0.0141 | 1.09e+03 / 5.32e+03 / 28.4 / 1.6e+03 / 0.0169 | 489 / 4.45 / 1.39 / 4.45 / 0.834 | 6.67e+04 / inf / 5.63e+07 / 1.56e+08 / 5.57e+09 | 136 / inf / 4.06e+07 / 3.51e+07 / 6.68e+09 | no | holds | not shown |
| 12 | seen | 1 | 0 / 0 / 4e-07 / 2.6e-05 / 1.44e-12 | 0 / 0 / 73 / 4.74e+03 / 0.000264 | 0 / 0 / 20.1 / 1.3e+03 / 7.24e-05 | n/a / n/a / 3.64 / 3.64 / 3.64 | n/a / n/a / 1.82e+08 / 1.82e+08 / 1.82e+08 | n/a / n/a / 5.01e+07 / 5.01e+07 / 5.01e+07 | yes | holds | reproduction only (seen data) |
| git | fresh | 9 | 36 / 0 / 0.000125 / 0.00813 / 4.52e-10 | 1.19e+04 / 0 / 0.0859 / 5.59 / 3.1e-07 | 1.17e+04 / 0 / 1.58 / 103 / 5.71e-06 | 1.02 / n/a / 0.0544 / 0.0544 / 0.0544 | 330 / n/a / 687 / 687 / 687 | 325 / n/a / 1.26e+04 / 1.26e+04 / 1.26e+04 | yes | holds | not shown |
| macro | fresh | 2 | 2 / 0 / 8.2e-06 / 0.000533 / 2.96e-11 | 1.55e+05 / 0 / 26.3 / 1.71e+03 / 9.51e-05 | 2.15e+07 / 0 / 0.165 / 10.7 / 5.97e-07 | 0.00722 / n/a / 159 / 159 / 159 | 7.76e+04 / n/a / 3.21e+06 / 3.21e+06 / 3.21e+06 | 1.07e+07 / n/a / 2.02e+04 / 2.02e+04 / 2.02e+04 | yes | holds | not shown |
| squad | fresh | 20 | 960 / 0 / 2.9e-05 / 0.00189 / 1.05e-10 | 1.53e+05 / 0 / 29.4 / 1.91e+03 / 0.000106 | 960 / 0 / 139 / 9.02e+03 / 0.000501 | 159 / n/a / 0.212 / 0.212 / 0.212 | 159 / n/a / 1.01e+06 / 1.01e+06 / 1.01e+06 | 1 / n/a / 4.78e+06 / 4.78e+06 / 4.78e+06 | no | holds | not shown |

## Assembly per row (transferred; where read; how read; counts per colour)

| Row | Transferred | Where read | How read | Counts (T / C / B) |
|---|---|---|---|---|
| 1p | the question's address | the session WHITE of the documents (held) | lookup; DEFICIT: the model reads the documents | T: 1 lookup per task (one address per session); C: 16 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 2 | the question's address | the held plan | lookup; DEFICIT: ReWOO's planner, tools and solver | T: 1 lookup per task (one address per task); C: 16 tasks, 16 at DEFICIT; B: every task through the arm [measured] |
| 3 | the series' address | the held change points of the development series | lookup; DEFICIT: the segmentation pass | T: 1 lookup per task (one address per task); C: 4 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 3n | the recording's address | the held behaviour states | lookup; DEFICIT: the segmentation pass | T: 1 lookup per task (one address per task); C: 1 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 4 | the cell's address | the held change signatures | lookup; DEFICIT: the hypothesis refits | T: 1 lookup per task (one address per task); C: 2 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 5 | the state's address | the held policy table | nearest held state; DEFICIT: the controller's own solve | T: 1 lookup per task (one address per task); C: 2 tasks, None at DEFICIT; B: every task through the arm [measured] |
| 6 | the seed's address | the held generator | replay from the seed; DEFICIT: the amplitudes | T: 1 lookup per task (one address per session); C: 2 tasks, None at DEFICIT; B: every task through the arm [measured] |
| 7 | the configuration's address | the held failure model | lookup; DEFICIT: repeated trials | T: 1 lookup per task (one address per task); C: 3 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 7d | the configuration's address in its state | the held failure model per state | lookup; DEFICIT: repeated trials | T: 1 lookup per task (one address per task); C: 3 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 8 | the cell's address | the held weighted sum | lookup; DEFICIT: the queries | T: 1 lookup per task (one address per task); C: 1 tasks, 0 at DEFICIT; B: every task through the arm [measured] |
| 11 | the question's address | the group's held answer | lookup; DEFICIT: the members' reads and the vote | T: 1 lookup per task (one address per task); C: 4 tasks, 4 at DEFICIT; B: every task through the arm [measured] |
| 12 | the law's address | the held law form | lookup; DEFICIT: the symbolic search | T: 1 lookup per task (one address per task); C: 1 tasks, 1 at DEFICIT; B: every task through the arm [measured] |
| git | 1 tip id + 4k syndromes | the receiver's held syndromes of the record | one solve: Berlekamp-Massey, Cantor-Zassenhaus roots, values; each change named as its operator (kick, relation, order) at its place | T: 1 lookup per cell; C: 1.17e+04 bits in all, positions scanned 0; B: bisect: 5.89e+04 bits; tree diff: 8.99e+04 bits; Minsky-Trachtenberg: 1.19e+04 bits; ddmin (scaled from its cells): 1.5e+05 bits [measured] |
| macro | prefix statistics + max-tree nodes | the host's statistics kept as written | max-tree descent (kicks); score profile search (operator, relation); each break named as its operator at its onset | T: 1 lookup per cell; C: 2.15e+07 bits of statistics read; B: the record once per cell (1.55e+05 bits); named C 3, B 0, T 5 of 5 [measured] |
| squad | the question's state (one encoder pass) + the address | the held (sentence minus particle) states in the reader's own representation | SELECT inverted: the nearest held state; the particle is the answer; DEFICIT: the reader on the paragraph | T: 1 lookup per question; C: {'particle (SELECT inverted)': 11, 'paragraph': 9}; B: 1 paragraph per question (reader), 1 call per question (RAG); F1/EM {"exact landing": [0.083, 0.05], "held structure": [1.0, 1.0], "blue_reader": [0.783, 0.75], "blue_rag_google/gemini-4-carbon": [1.0, 1.0], "blue_rag_openai/gpt-oss-120b": [0.634, 0.4], "boundary_address_removed": [0.007, 0.0], "boundary_address_shuffled": [0.007, 0.0]} [measured] |

## Passports

- **1p:** inputs: 13; canonical: 4f3e011ae91b71ac4a3399fc6c4e5c95af2d66b2f579aad451c8fdc7719ee737; raw: b5a91cf04a1a4ed1a36015d23ec3e7a9eb4abf5fea0f845bb2b5588a67b1a100; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 1p; seconds: 74.6 [measured]
- **2:** inputs: 15; canonical: 4bc1bfe61d525e365725593dc298b9bd8b3ab2665787c836cec93722d9041ad5; raw: b125835915c2150e4c77dd13bf0e445bc006bd9052b08f7c3a51ddca14aecaa8; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 2; seconds: 119.85 [measured]
- **3:** inputs: 50; canonical: 75eaca91a43003f6da2df6e46b97924a18f5a2b5b28b97643cac2ff7f2d4873f; raw: a5b1b6009ff771bc50ed57b872ce766dcc4aeacb07cdbca32bd242cb788546a3; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 3; seconds: 4.47 [measured]
- **3n:** inputs: 10; canonical: e8ec64725fb561066d068988232ec2b341855757caed206cdd4b6099bc59425a; raw: 03375b0908955daec61fae3ab9ff45494bdcd2e8ef2de82fa8cc20676bad5b82; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 3n; seconds: 3.92 [measured]
- **4:** inputs: 10; canonical: f03879dab450fd37a53649ba03c27cdb842399f0a8a703636a9dd734daea2e48; raw: 917f2afb106ff202fc91b1e4481cff4c5383fd94902a4ffa30ac3b41d5501ceb; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 4; seconds: 41.91 [measured]
- **5:** inputs: 9; canonical: 8ceb98d24808efb45e31cc1fd2cf2ba64ec7bf4d75f8c4bfbfece500a61d367d; raw: 1c6376b16f855a392dacb8437b244210b8dda1908906b42cb6e3229b03b24ad4; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 5; seconds: 103.22 [measured]
- **6:** inputs: 6; canonical: ff6d4248df08a47f80c76fa5394d45712324c63ad2ee428cc539585b1beea73e; raw: fcf332614d04b8c43562ca799cc311ff76a600e0cc784e21f0535e54de6d4ac1; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 6; seconds: 37.8 [measured]
- **7:** inputs: 6; canonical: 6b0be99fa98a03ba92e67c2a9d0ac0967eade8b6c7d3aa6f29305a6f3c48b035; raw: 5dd39e969ce1898484c7fec66ca736f1a924e05d9df13fa5267fc6385b535b9e; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_ENGINE=cyan2 CYAN1_RESULTS_TAG=_c5dev_r7 CYAN1_ROW7_DB=C:\cyan1_row7 python cyan1.py dev 7; seconds: 8.0 [measured]
- **7d:** inputs: 7; canonical: e7dee8baa8f4426269a51fedc6d152e788f29cf77f95f52cba01a3b3fecce5eb; raw: 588d8fd084c0e7d9dc12fe294cb094cfe90a26e29379694a8682f7b58f236b18; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_ENGINE=cyan2 CYAN1_RESULTS_TAG=_c5dev_r7d CYAN1_ROW7_DB=C:\cyan1_row7 python cyan1.py dev 7d; seconds: 7.85 [measured]
- **8:** inputs: 9; canonical: 223b1e630a1a8936d4afb3306f0dc7377b0216693ebc44824048c409b1b7d867; raw: 58f8b5f36ee2198c86fcb8fd4fae470d37f10e2d0367d7b9ec63bf10b3fa3fa2; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 8; seconds: 50.87 [measured]
- **11:** inputs: 14; canonical: 371280d7f3b996a81742faceced749d47301ffdb22efdb83cda5d65498449c5d; raw: 8569ef45784e4e3e6401c43edc51f684d1dc423f1deac99189ca7d74b53f8831; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 11; seconds: 28.9 [measured]
- **12:** inputs: 9; canonical: 22eebdc042bd8b1370d99c4323a721042b3224154cc74dd34f29a97e4096d2df; raw: 6dcafbcdf0b42dec2bd58ee47312d828a093cc3abed62cd4d38bd08dda8f57d2; rerun: cd experiments/cyan1 && CYAN1_API_PHASE=dev CYAN1_API_RETRIES=12 CYAN1_API_RETRY_CAP_S=60 CYAN1_API_WORKERS=12 CYAN1_ENGINE=cyan2 CYAN1_HOTPOT_DEV_N=4 CYAN1_RESULTS_TAG=_c5dev CYAN1_ROW7_DB=C:\cyan1_row7 CYAN1_SEEN={"3":"all","3n":"all","4":"all","12":"all"} python cyan1.py dev 12; seconds: 157.64 [measured]
- **git:** file: DEV_C5_GIT.json; sha256: 743687c508b39305dba4ac004cfd49f6844a00f6e267373b30a09c31dc94ca48 [measured]
- **macro:** file: DEV_C5_MACRO.json; sha256: 7ffb83dc1fd3662cee410bb566a1dd2553fc3bb8b9fbb32b94a7de85eb5e133c [measured]
- **squad:** file: DEV_C5_SQUAD.json; sha256: 730a99600c50339347bdeed685b0a97fe321085beab79bb4c5ffb730036cccc9 [measured]
