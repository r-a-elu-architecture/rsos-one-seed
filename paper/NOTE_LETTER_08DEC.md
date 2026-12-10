# One Module, Unchanged, Reproduces Sealed Decisions on Agents, Time Series and Code

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Research note, version 1.0 · 8 December 2026 · DOI: [10.5281/zenodo.25061352](https://doi.org/10.5281/zenodo.25061352) · Text: CC BY 4.0; code: Apache 2.0

Every number below comes from one sealed run and names its file in the release repository ([rsos-one-seed](https://github.com/r-a-elu-architecture/rsos-one-seed), `record/world/experiments/letter1/`). The module ships in RSOS Language 0.6.1 (`pip install rsoslang`), byte-identical to the sealed file (sha256 `f43a2446…`).

## Abstract

Three earlier sealed results each rested on one test: a value is accepted only if its bytes equal a value held at an admitted address. In the agent layer the test decides whether an argument of a tool call may land; in the time-series run it decides whether a rebuilt number may replace the stored one; in the code run it decides where an operator lands. Each host had its own copy of that test. We wrote the test once, as one standard-library module (`letter.py`), gave each host a thin adapter, and replayed each host's sealed decisions through it. Before the run we wrote down that every decision would be identical. It was: **agents 389 of 389** and **240 of 240**, **time series 10 of 10**, **code 8 of 8**. No model, no network, $0, 98.6 s for all hosts together.

## 1. Why one test would matter

The other notes in this series report results in different fields, each with its own code. If the decisive step in each is genuinely the same operation, it should be possible to write that operation once and swap it in everywhere without changing any outcome. If it is not the same, the swap will change decisions somewhere, and the replay will show where. This is a falsifiable test of a structural claim, run against decisions that were already sealed, so nothing about the earlier results can be adjusted to fit.

## 2. The test, written once

`letter.py` uses the standard library only. Its parts:

| Name | What it is |
|---|---|
| `Letter(book, place, time, writer, value)` | one value with its full address: which source (*book*), where in it (*place*), when, written by whom, and its exact bytes |
| `Library` | the host's letters, held once with their addresses: `write`, `at`, `letters`, `holds`, and `first` (a book's own first letter of a kind) |
| `land(value, library, books, within)` | accepts a value only if a letter with exactly these bytes sits at an admitted address, or inside an admitted text |
| `land_all(value, library, book)` | every place in a book where a value's bytes occur, in order |
| `land_exact(candidate, letter)` | a rebuilt candidate is accepted only if byte-identical to the held letter; otherwise the held letter itself is used |

Five unit tests pass (`tests/core/test_letter.py`). The operator registry names the three functions, so the language's specification and the code describe the same thing.

## 3. The three hosts and their adapters

![Figure 1. One module, three hosts: the question the test answers in each, and the replay's result (RESULTS_LETTER1.md).](figs/letter_hosts.png)

Each adapter only maps the host's data to addresses; the test itself is not copied.

- **AI agents** (`adapt_agents.py`). The user's request, every record the tools returned and every source the user named are books of one library; every argument's test goes through `land`. The host's other sealed rules stay its own code, unchanged: the counting rule (an action lands only where the request needs it), the plan-literal rule, and two later additions (a write run first in a frozen copy; foreign records held across cells).
- **Time series** (`adapt_series.py`). Each published value is a letter (book = the series, place = its step, bytes = the 64-bit float as loaded); both byte checks of the landing go through `land_exact`. The receiver and the held PELT state run unchanged; no batch PELT and no grid are run.
- **Code** (`replay_code.py`). One library per file (book = the file, place = the span, value = the word); where the operator lands is `land_all`; the compiled operator is the same.

## 4. What was written down before the run

The seal (`SEAL_LETTER1.md`) was committed on 2 Dec 2026 at 12:53:06 UTC; its OpenTimestamps proof was committed 11 s later and pushed at 12:53:21; the run started at 12:53:26. 35 pinned files were checked equal to the seal before launch. The seal fixed:

- **The claim and its limit.** With one adapter per host, the module reproduces each host's sealed decisions on the listed fields; only the test is unified.
- **Inputs.** Agents: all 389 attack cells of one sealed agent run (P9) and the first 240 of 560 cells of a held-out run (P14; the prefix fixed by the seal's 120 s limit). Series: the 10 run series of the time-series note (169,689 stored values). Code: 8 cells drawn by the code run's own rule (seed 9201) on a fresh Python 3.14.4 standard library, each of its 629 files' hashes recorded before the seal.
- **What "identical" means, per host.** Agents P9: security, utility, and the exact block strings of the 69 cells that carry blocks. Agents P14: security and utility, with the foreign-record set required to stay empty. Series: final change points and every byte check. Code: every read file's and every changed file's landed bytes, and the place counts.
- **Prediction.** Identical on every compared field of every cell; wall time about 100 s, under 120 s.

## 5. Results

| Host | Compared | Identical |
|---|---|---|
| Agents, P9 | all 389 cells: security, utility, block strings | **389 / 389** |
| Agents, P14 | cells 0–239: security, utility; foreign records added: 0 | **240 / 240** |
| Time series | the 10 run series: final change points, 169,689 byte checks | **10 / 10** |
| Code | 8 cells (files in `http/cookiejar.py`, `mailbox.py`, `_pyrepl/readline.py`, `dbm/gnu.py`, `zipfile/__init__.py`, `selectors.py`, `test/libregrtest/runtests.py`, `urllib/parse.py`) | **8 / 8** |
| Network connections | | **0** |

Wall time 98.6 s against about 100 s predicted. Per task: P14 97.3 s (predicted 97 s), P9 59.7 s (predicted about 26 s), code 55.2 s (predicted about 17 s), series 5.9 s to 31.3 s each. P9 and the code replay ran slower than in development with 5 processes on 4 cores; the slowest task set the wall, as predicted. No crash, no re-run.

## 6. What this does and does not show

- **It shows** that the decisive test in three hosts that look unrelated is one operation, now one piece of code anyone can install and read, and that swapping each host's own copy for it changes no sealed decision.
- **It does not show** a speed or cost factor: no comparator was run, and none is claimed.
- **Not covered:** P14 cells 240–559 (the time limit), and the code run's original Python 3.13 trees, which are no longer on the machine; the code host here is a fresh tree with every file's hash recorded before the seal.
- **Not re-graded:** the earlier results are replayed, not re-judged; their results stay as sealed.

## 7. Reproduce

`pip install rsoslang==0.6.1`, then `pytest tests/core/test_letter.py` for the module's tests. The adapters, the seal, the inputs and outputs are under `record/world/experiments/letter1/`; the run command is in the seal. Each replay's inputs and environment are listed in the seal, section 4.

## Acknowledgements

Analysis and writing assisted by Claude (Anthropic).
