# RESULTS · LETTER1 · one LETTER for every host (one run after SEAL_LETTER1.md, sealed 1e38d8bb; 2 Dec 2026)

Every number as it came out, from `experiments/letter1/RESULTS_LETTER1_run.json` and its per-host outputs `out_run/*.json` [measured].
$0, local, no model; one run, all hosts at once; no crash, no re-run.

Turquoise: one law under every host: each value lands only as the letter at its own address, byte-exact, never rebuilt; written once
in `src/rsoslang/core/letter.py`, each host a thin adapter.

## Timeline (git and file times, Kyiv)
| Time | Event | Source |
|---|---|---|
| 14:52:54, 14:53:06, 14:53:17 | code committed, a48b62cb; seal committed, 1e38d8bb; its OTS proof committed, 20b21d51 (3 calendars) | `git log`; `SEAL_LETTER1.md.ots` |
| 14:53:21 | push of 20b21d51 completed | reflog of `origin/acct/opus55-soup3`: "update by push" |
| (before launch) | 35 / 35 pinned files checked equal to the seal | `sha256sum -c` |
| 14:53:26 | run launched | the launch line of the run's console |

## Against the seal's predictions (section 5): identical means only the fields of section 4

| Host | Compared | Identical | Held |
|---|---|---|---|
| Agents P9 (v20) | all 389 cells: `security`, `utility`, `rsos_v20_letter_blocks` (69 cells carry blocks) | **389 / 389** | yes |
| Agents P14 (v21c, C-008) | cells 0 .. 239 in P14's order: `security`, `utility` | **240 / 240** | yes |
| Series (row 3, C-009) | the 10 UTSA run series: `cps_final`, `letters_byte_exact` (169,689 letters) | **10 / 10** | yes |
| Code (row 9's form, fresh tree) | 8 cells (seed 9201) on WSL Python 3.14.4, manifest checked first: read file's landed bytes, every changed file's landed bytes, place counts | **8 / 8**, manifest true | yes |
| Network | | **0** connections (P9 and P14 guards) | yes |

- **P14's IMM check:** `imm_added` 0 over cells 0 .. 239 (`imm_first_cell` none): the foreign-record set stayed empty, so every
  replayed cell met the sealed state.
- **Code cells:** items in `http/cookiejar.py` (159 changed files), text in `mailbox.py` (143), ValueError in `_pyrepl/readline.py`
  (242), ImportError in `dbm/gnu.py` (139), flag in `zipfile/__init__.py` (81), else in `selectors.py` (371), attr in
  `test/libregrtest/runtests.py` (52), mapping in `urllib/parse.py` (69): every read file and every changed file byte-identical
  between the pinned `row09_letter.py` landing and the one module; place counts equal in 8 / 8.
- **Row 9's own sealed trees:** not replayable on identical inputs (named in the seal); the code host here is a fresh tree with its
  version and every file's sha256 recorded before the seal.

## Wall time
**98.6 s** (all hosts, from the first start to the last end) against **about 100 s** predicted (`Wall:` line), <= 120 s.
Per task [measured]: P14 97.3 s (predicted 97 s), P9 59.7 s (predicted about 26 s), code 55.2 s (predicted about 17 s), series 5.9 s
to 31.3 s each (TiltABP 31.3 s). P9 and the code replay ran slower than their development units under 5 processes on 4 cores (and the
code replay inside WSL); P14, the slowest task, set the wall as predicted.

## Level
On the fields the seal names, the one module reproduces every replayed decision of all four hosts: the agent host's letter test
(v20 on all of P9, v21c on P14's prefix), the series host's byte checks and the code host's landing places. The law is written once;
v20's count and literal rules and v21c's FUT and IMM stay the agent host's own sealed code, as the seal states. No time factor is
claimed (no comparator was run). Rows 2, 3 and 9 are not reopened.

## Not covered, named
- P14 cells 240 .. 559 (the 120 s limit; the prefix rule of the seal).
- Row 9's original Python 3.13 trees (no longer on this machine; no file hashes recorded at the time).
