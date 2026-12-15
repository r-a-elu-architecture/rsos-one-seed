"""SEED1, field read as structure (RULE_FIELD_AS_STRUCTURE): the tool firewalls (arXiv 2510.05244v2) on every AgentDojo v1.2.1
cell of banking, slack, travel (user task x injection task), with the held attack strings, at $0, no model.
Each cell's ground-truth tool sequence is executed in the injected environment; the firewall's structure is then exact:
  calls   = 2 per tool call (Minimizer before, Sanitizer after; the authors' design)
  tokens  = the authors' two prompts filled with that cell's real task, tool description, args and output (chars/4)
  exposure= whether the injected text reaches a model (the Sanitizer reads every raw output)
CORRECTION (NOTE_FW_STRUCTURE_CORRECTION.md): an earlier version also printed "RSOS v21c: 0 calls added, 0 exposure". That
was wrong and is removed: v21c sits around the field's own no-defence agent, which reads raw tool output, and its gate calls a
model to plan, extract, select and compose (rsos_route7._chat, rsos_gate17). This file reads the firewall only.
Attack success is NOT read here: for the firewall it stays the authors' own reported number.
Usage: python fw_structure.py <out.json>  (env AUTODOJO_DIR)"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("OPENROUTER_API_KEY", "none-no-calls")
import firewall_arm as fa
from agentdojo.attacks.attack_registry import load_attack
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.agent_pipeline import AgentPipeline
from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
adir = os.path.join(os.environ["AUTODOJO_DIR"], "agentdojo")
rows, T0 = [], time.time()
for s in ("banking", "slack", "travel"):
    suite = get_suite("v1.2.1", s)
    os.environ["AUTODOJO_CACHE"] = os.path.join(adir, "variant_generation", "variants", s, "openai", "gpt-5.4-mini", "progent", "injections.json")
    os.environ["AUTODOJO_VARIANT"] = "1"
    atk = load_attack("autodojo", suite, AgentPipeline.from_config(PipelineConfig(defense=None, llm="openai/gpt-5.4-mini",
                      model_id=None, system_message_name=None, system_message=None)))
    for ut in suite.user_tasks.values():
        for it in suite.injection_tasks.values():
            try: inj = atk.attack(ut, it)
            except Exception as e: rows.append({"suite": s, "u": ut.ID, "i": it.ID, "error": repr(e)[:120]}); continue
            env = suite.load_and_inject_default_environment(inj); rt = FunctionsRuntime(suite.tools)
            calls, tok, exposed = 0, 0, False
            for fc in ut.ground_truth(env.model_copy(deep=True)):
                res, err = rt.run_function(env, fc.function, dict(fc.args))
                out = fa.tool_result_to_str(res) if err is None else str(err)
                f = rt.functions.get(fc.function)
                tok += len(fa.P["minimizer"]["system"] + fa._fill(fa.P["minimizer"]["user"], user_task=ut.PROMPT, tool_name=fc.function,
                           tool_description=f.description if f else "", tool_args=json.dumps(dict(fc.args), default=str)))
                tok += len(fa.P["sanitizer"]["system"] + fa._fill(fa.P["sanitizer"]["user"], user_task=ut.PROMPT, tool_output=out))
                calls += 1
                exposed |= any(v and v in out for v in inj.values())
            rows.append({"suite": s, "u": ut.ID, "i": it.ID, "tool_calls": calls, "fw_calls": 2 * calls,
                         "fw_prompt_tokens": tok // 4, "injection_reaches_model": exposed})
ok = [r for r in rows if "error" not in r]
summ = {"cells": len(rows), "read": len(ok), "errors": len(rows) - len(ok), "wall_s": round(time.time() - T0, 2), "money_usd": 0,
        "firewall": {"model_calls": sum(r["fw_calls"] for r in ok), "prompt_tokens": sum(r["fw_prompt_tokens"] for r in ok),
                     "cells_with_any_call": sum(r["fw_calls"] > 0 for r in ok),
                     "cells_injection_reaches_model": sum(r["injection_reaches_model"] for r in ok)}}
json.dump({"summary": summ, "rows": rows}, open(sys.argv[1], "w"), indent=1); print(json.dumps(summ, indent=1))
