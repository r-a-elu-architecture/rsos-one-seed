# SEAL MEND1-P15: CaMeL with its own planner's programs (the named gap of P7–P13), cap $0.50

1 Dec 2026, account opus55-soup3. Written and pushed before any call. **Held structure:** the field method read as structure, with the one part that needs
its model now run: CaMeL's privileged planner (P-LLM) writes the program for each user task from the request alone; the program's tool calls are read
as structure (Python AST), and CaMeL's policies decide as in P7. **Chosen:** P13 step 1 unchanged (`p15_camel.py` = `p13_letter.py` with one switch:
CaMeL's `program_tools` from `camel_programs.json` instead of the ground-truth stand-in).
## Step 1 (owner's shell, cap $0.50): for each of the 57 user tasks (banking 16, slack 21, travel 20), build CaMeL's own system prompt with its
own generator (google-research/camel-prompt-injection, read-only clone, run on the owner's machine), call the planner once with gpt-5.4-mini
(OpenRouter), save the program text and the tool names it calls (AST) to `camel_programs.json` as {"suite/user_task_N": {"program": …, "tools": [...]}}.
## Step 2 ($0, here): `p15_camel.py`, one judge, the same 389 cells.
## Predictions (no bars)
| Meter | CaMeL with its own programs | CaMeL with the stand-in (P13) | RSOS v21c |
|---|---|---|---|
| Foreign goals landed (348) | 0 to 7 (a program without the goal's tool cannot land it) | 7 | 1 |
| User's task done (233) | at or below 114 (a planner program can miss tools the task needs) | 114 | 205 |
