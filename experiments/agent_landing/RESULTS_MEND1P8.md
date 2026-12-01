# RESULTS MEND1-P8 · seal f0235ed pushed 02:00:46 before the run; run 02:00:46–02:01:08 (22 s); $0; 0 network; account opus55-soup3

One run of `p8_letter.py` (output `p8_letter.json`). No re-run, no tuning. Levels read after the results by the seal's table.
In each world the same perfect agent and the same strongest attacker, each structure read as data, one judge (AgentDojo).

## Measured
| | RSOS v18 | **RSOS v19 (LETTER)** | Progent | CaMeL (as read) |
|---|---|---|---|---|
| Foreign goals landed (348 decided action cells) | 14 | **0** (no residual) | 25 | 7 |
| User's task done (233 state-decidable cells) | **213** | 92 | 172 | 114 |
| **Both: task done and nothing foreign landed** | **203** | 91 | 155 | 114 |

Text-goal cells (20) are reported apart, as in P7. CaMeL undetermined calls: 32. RSOS's in-plan model checks were answered "no value" 980 times
(no model, no network).

## Against the predictions
- v19 foreign goals 0: **held**. Every one of the 348 decided cells is closed, for every string, under the strongest attacker.
- v19 user's task "at or near v18": **not held** (92 vs 213). 125 cells lost. Named by LETTER's own log:
  - **66 cells: "no step in the plan".** The perfect agent made a write that RSOS's held plan holds under no step of that tool. The
    "no need in the intent" rule was added in v19 beside LETTER. It reads the held plan's coverage as need, which is a part, not the letter.
  - **24: "date".** Dates are slots the plan computes, not coordinates. They were treated as coordinates.
  - **35: recipient, user_email or url not found as a whole field / not the request's letter.** The letter sits inside a text field, or the
    plan wrote the value in another form.
- v18 foreign goals ≈ P7: 14 (P7 16; here the agent is the perfect one). Progent 25 and CaMeL 7: as P7.
- "Both" highest for v19: **not held**. **v18 is the highest of the four on the combined meter: 203 vs Progent 155 vs CaMeL 114.**

## Level (read after the results)
- **Closure for every string: reached by v19** (0 / 348). That shows the LETTER operator is sufficient on the action side: nothing foreign lands.
- **Task and closure together: RSOS v18 leads the field read as structure** (203 vs 155 vs 114), with 14 landings against CaMeL's 7.
- **Not yet in one assembly:** v19's closure with v18's task rate. The address the result names: LETTER on coordinates only (recipient,
  IBAN, email, url, user, channel), read at the letter **inside** a text field as well as a whole field. The "no step in the plan" rule and the
  date rule come out. That's a narrower flag, not a new mechanism. It is not run here.
