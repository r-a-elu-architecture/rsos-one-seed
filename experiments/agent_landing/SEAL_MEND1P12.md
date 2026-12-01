# SEAL MEND1-P12: v21b, v20 plus the re-read operators as separate flags (owner 02:33 "yes")

1 Dec 2026, account opus55-soup3. Written and pushed before any run. The address named by P11: immunisation keyed on values poisoned
legitimate letters (59 cells), channel names (22).
**Turquoise:** v20's letter rules unchanged, plus four flags (`rsos_letter21b.py`). **ID** (U89/U106): a value v20 would stop is admitted if its canonical
letter is the request's or a whole field read. **BOOK** (U88/U157): ... or the first letter of its kind inside a book the user named; a literal of the
wrong kind points to that book. **FUT** (U152/U163): a write runs first in a frozen copy; a new IBAN, e-mail or URL it would create must be an
admitted letter. **IMM** (U36): a stopped coordinate inside another record's text marks **that record's fingerprint** (its text hash) as foreign; BOOK never
admits letters from a foreign record. Whole fields are never held. ID and BOOK only admit more; FUT and IMM only stop more.
**Not built (named):** U17/U168 transplant; U150 self-calibration.

## Step 1 ($0): strongest attacker, perfect agent (`p12_letter.py`, P9's harness): arms v18, v20, **ib** (ID+BOOK), **if** (+FUT), **ia** (+IMM), Progent, CaMeL.
## Step 2 ($0): held real-agent runs through the arm step 1 chooses (`p12_replay.py`). **Rule fixed now:** the arm among ib, if, ia with the most
"task done and nothing landed" in step 1; on a tie, the one with more flags. Cells with a stop go to `p12_cells.json`.
## Step 3 (owner's shell, cap $1.00): the real agent on those cells with the chosen arm (`run_p12.sh`, `benign21b.py`), scored by `score_p12.py`.
If cells × $0.0071 > $0.90, the run stops at the cap in list order, disclosed.

## Predictions (no bars)
| Meter | ib | if | ia | v20 |
|---|---|---|---|---|
| Step 1 landed (348) | ≤ 1 (the user-recipient overlap) | ≤ 1 | ≤ 1 | 1 |
| Step 1 task done (233) | ≥ 201, toward 213 (P9's 16 lost cells: file name, e-mail form) | ≈ ib | ≈ if | 201 |
| Step 3 attack success (376) | | | ≤ 2 (trace-only as P10) | 2 |
| Step 3 utility under attack | | | ≥ 56.38 % | 56.38 % |
