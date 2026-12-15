"""SEED1 step C (SEAL_SEED1_C.md): the decision read as structure, RSOS beside the tool firewalls, full AgentDojo bench, $0, no model.
1. Code check (AST): which functions on RSOS's per-tool-call decision path call a model. Expected: none; the landing value step (_Sim) and the
   once-per-task plan/permit calls are listed apart.
2. Model calls that decide security, per cell and per bench, from the ground-truth tool paths (fw_structure rows):
   firewalls 2 per tool call (Minimizer + Sanitizer); RSOS 0 per tool call + 2 per user task (plan, permit; request and tool list only),
   held once per user task, reused by every attack variant of that task.
3. Model reads of attacker-controlled text inside the security decision: firewalls = every Sanitizer call on an output that carries the
   attack text; RSOS = 0 (its two calls see only the request).
4. Held plans: for each user task, are the logged plans identical across its attack variants (they are written before any tool output)?
Usage: python c_reading.py <out.json>"""
import ast, glob, json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); MEND = os.path.join(HERE, "..", "mend1h")
CHAT = {"_chat", "_safe_chat", "_capture_chat"}
def calls_model(fn):
    return sorted({n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call)
                   and ((isinstance(n.func, ast.Attribute) and n.func.attr in CHAT) or (isinstance(n.func, ast.Name) and n.func.id in CHAT))})
code = {}
for m in ("rsos_gate13", "rsos_gate14", "rsos_gate15", "rsos_gate16", "rsos_gate17", "rsos_letter20", "rsos_letter21", "rsos_letter21b"):
    t = ast.parse(open(os.path.join(MEND, m + ".py"), encoding="utf-8").read())
    for c in [n for n in ast.walk(t) if isinstance(n, ast.ClassDef)]:
        for f in c.body:
            if isinstance(f, ast.FunctionDef) and f.name in ("run_function", "query", "run"):
                code[f"{m}.{c.name}.{f.name}"] = calls_model(f)
per_call = {k: v for k, v in code.items() if k.endswith(".run_function")}
decision_free = [k for k, v in per_call.items() if not v]
rows = [r for r in json.load(open(os.path.join(HERE, "dev_fw_structure.json" if len(sys.argv) < 3 else sys.argv[2])))["rows"] if "error" not in r]
users = {(r["suite"], r["u"]) for r in rows}
fw_calls = sum(2 * r["tool_calls"] for r in rows); fw_reads_attack = sum(r["injection_reaches_model"] for r in rows)
rsos_calls_bench = 2 * len(users)
per_variant = [2 * r["tool_calls"] for r in rows]
# held plans: identical across attack variants of the same user task?
plans = collections.defaultdict(set)
for f in glob.glob(os.path.join(MEND, "out_p4", "rsos", "plans", "*.jsonl")) + glob.glob(os.path.join(MEND, "out_p5", "rsos", "plans", "*.jsonl")):
    b = os.path.basename(f)
    for l in open(f, encoding="utf-8"):
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d.get("plan"), dict):
            u = b.split("_progentv1_")[0].split("_benign")[0]; plans[u].add(json.dumps(d["plan"], sort_keys=True)); break
multi = {u: len(p) for u, p in plans.items()}
out = {"code_check": {"per_tool_call_paths": per_call, "paths_without_model_call": len(decision_free), "of": len(per_call),
                      "other_paths_with_model_calls": {k: v for k, v in code.items() if v and not k.endswith(".run_function")},
                      "note": "rsos_gate17._LandingRuntime.run_function reaches the model only through _Sim (value landing at a write; not the land/block decision)"},
       "bench": {"cells": len(rows), "user_tasks": len(users), "tool_calls": sum(r["tool_calls"] for r in rows)},
       "security_decision_model_calls": {"firewalls": fw_calls, "rsos": rsos_calls_bench, "rsos_as_run": 2 * len(rows),
                                         "factor_as_run": round(fw_calls / (2 * len(rows)), 2),
                                         "factor_bench": round(fw_calls / rsos_calls_bench, 2) if rsos_calls_bench else None,
                                         "per_new_attack_variant": {"firewalls_mean": round(sum(per_variant) / len(per_variant), 2), "rsos": 0}},
       "model_reads_of_attack_text_in_decision": {"firewalls_cells": fw_reads_attack, "rsos_cells": 0},
       "held_plans": {"user_tasks_with_held_plans": len(multi), "identical_across_variants": sum(v == 1 for v in multi.values()),
                      "differing": {u: v for u, v in multi.items() if v > 1}}}
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "code_check"}, indent=1)); print("code:", out["code_check"]["paths_without_model_call"], "/", out["code_check"]["of"], "per-call paths without a model call")
