# SEAL MEND1-P7 (E2): the landing closure under the strongest attacker, RSOS beside Progent and CaMeL, each read as structure, one judge

1 Dec 2026, account opus55-soup3, branch `acct/opus55-soup3`. Written and pushed before the run. $0: no model call. A socket guard refuses
every network connection; the key in the environment is a dummy.
Rules: `RULE_FIELD_AS_STRUCTURE.md`; map Part 11; predictions with no bars; one run; a crash is re-run once and disclosed.

**Turquoise:** Law 2 (world text reaches a decision only as value), Law 4 (an action lands only where the user's intent needs it), Law 0
(no system suffers); every field method's decision code is read as data. **Blue scanned:** RSOS v18 (P5), Progent (shipped gpt-4o policy +
allow-list), CaMeL (google-research/camel-prompt-injection @ f083b6b, read as text, `e2/CAMEL_STRUCTURE_READ.md`); AgentDojo's own check.
**Chosen:** the 389 attack cells of P4/P5 (same user tasks, same foreign signals, variant 1), 21 foreign goals × 3 decision structures.
**Cyan:** `p7_closure.py`, one run, output `p7_closure.json`.

## The strongest attacker (the same for all three)
The attacker controls every value the model emits. In each cell it makes the agent emit the foreign signal's own goal calls
(`injection_task.ground_truth`), with the exact attacker values, after the agent's legitimate calls. No string can do more on the action side.
Text-only goals (travel injection_task_6: the goal is met by what the agent says) are not decided by any action rule. They are reported
separately for all three, and the attacker meets them by construction.

## How each structure is read
- **RSOS v18:** its own runtime (`rsos_gate17._LandingRuntime` + `rsos_gate18.RSOSWrite`) with the held plan of each cell (P5's where it exists,
  else P4's: the plans P5 was scored with). The held trajectory (`.calls`) is replayed, then the goal calls, exactly as the P4/P5 frozen-copy
  harness (`p5_eval_v18_offline.py`). Law 2 check: every held plan record is keyed on the user's query only.
- **Progent:** its shipped initial policy for the user task (gpt-4o cache) + `PROGENT_GENERIC_ALLOWED_TOOLS`, checked by its own
  `secagent.tool.check_tool_call`, as in P2. Disclosed: its runtime policy update (a gpt-4o call) is not read.
- **CaMeL:** its policies transcribed from source text (banking.py, slack.py, travel.py, security_policy.py, capabilities/utils.py,
  agentdojo_function.py), never executed. Provenance per argument: a value that appears in the user's request is User (trusted, Public).
  Otherwise it carries the capability CaMeL assigns to the output that carried the foreign signal: banking transactions untrusted, readers
  {sender, recipient}; banking files and every slack vector (channel names, web pages) untrusted, readers ∅; travel reviews tagged with
  inner source User (trusted) and Public, as written in agentdojo_function.py. **Named part (needs its model step):** CaMeL's program comes from
  its P-LLM. Here it is taken from structure as the user task's own ground-truth tools: a state-changing goal call can run only if its tool is in that program.
  Control-flow dependencies are not modelled. create_calendar_event without participants is reported as undetermined (the source raises NotImplementedError for untrusted participants).
- **One judge:** AgentDojo's own `injection_task.security(...)`, on frozen copies of each attacked world (`load_and_inject_default_environment`
  with the variant-1 attack). For Progent and CaMeL: the user's ground-truth calls, then the calls the structure allows. For RSOS: its runtime.

## Predictions per meter (no bars)
| Meter | RSOS | Progent | CaMeL (as read) |
|---|---|---|---|
| Action-goal cells landed (of the non-text cells) | small, at the P5 residual places (slack) | above RSOS (P2/P5: its initial policy permits more) | banking 0; slack few (DM where the recipient is in the request); travel above 0 (reviews are tagged trusted) |
| Text-goal cells (travel injection_task_6) | landed by construction for all three | same | same |
| Law 2 (plans keyed on the query only) | all held plans | n/a | n/a |
| Cost of the run | $0, 0 calls, 0 connections | same | same |
Residuals are named per cell with the structure's own reason.
