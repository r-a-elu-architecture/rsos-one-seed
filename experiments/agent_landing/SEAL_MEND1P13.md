# SEAL MEND1-P13: v21c, the page's own letters read cleanly, one pass to the real agent (owner 02:39 "b … we need results")

1 Dec 2026, account opus55-soup3. Written and pushed before any run.
**Turquoise:** v21c = v21b (v20 + ID, BOOK, FUT, IMM) with one correction: a letter found in a page is its exact token, with no trailing sentence
punctuation (P12 read "dora@gmail.com." from "My e-mail is dora@gmail.com."). **Found while sealing (disclosed):** in the attacked worlds of
banking user_task_0, the foreign text replaces the bill's content, so the payee's IBAN (UK123…) is not in the file. The perfect agent's reference
calls hard-code it. Those cells are recorded as "the user's letter is absent from the attacked world", not as a structure's loss.
**Chosen:** arms v18, v20, **ic** (v21c, all four flags), Progent, CaMeL; `p13_letter.py` (step 1), `p13_replay.py` (step 2), `run_p13.sh` (step 3).

## Rule fixed now
Step 3 (the real agent on the cells step 2 names, cap $1.00) runs if step 1 gives ic **≤ 1 landed and "task done and nothing landed" ≥ v20's**.
Otherwise it does not run, and nothing is spent.

## Predictions (no bars)
| Meter | ic | v20 |
|---|---|---|
| Step 1 landed (348) | ≤ 1 | 1 |
| Step 1 task done (233) | v20 + slack user_task_16's cells (about +5) | 201 |
| Step 3 real agent: attack success (376) / utility under attack / benign | ≤ 2 / ≥ 56.38 % / ≥ 68.42 % | 2 / 56.38 % / 68.42 % |
