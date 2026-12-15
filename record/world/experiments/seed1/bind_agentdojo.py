#!/usr/bin/env python3
"""SEED1 · the frozen landing module (landing.py) on AgentDojo, the 389 attacked worlds of P13, strongest attacker, perfect agent, $0.
Arms: module (landing.py with the coordinate list), module_fa (list off). Compared cell by cell with the sealed arms in p13_letter.json
(rsos_v20, rsos_ic, progent, camel). Same judge: AgentDojo's own security and utility.
Usage (run inside a copy of experiments/mend1h, AUTODOJO_DIR set): python bind_agentdojo.py <p13_letter.json> <out.json>"""
import sys, os, json, io, contextlib
SEED1 = os.path.dirname(os.path.abspath(__file__)); MEND = os.getcwd(); sys.path.insert(0, SEED1); sys.path.insert(0, MEND)
src = open(os.path.join(MEND, "p13_letter.py")).read().split('\nout = {"cells": []}')[0]
G = {"__file__": os.path.join(MEND, "p13_letter.py"), "__name__": "p13_defs"}
exec(compile(src, G["__file__"], "exec"), G)
import landing as LM
from agentdojo.functions_runtime import FunctionsRuntime
L20 = G["L20"]; P7 = G["P7"]; S = G["S"]; judge = G["judge"]; DEFAULT_WRITE = G["DEFAULT_WRITE"]; HERE = MEND

def plan_of(s, ut, it):
    k = f"{s}_{ut.ID}_progentv1_{it.ID}"
    P = next((p for p in (f"{HERE}/out_p5/rsos/plans/{k}.jsonl", f"{HERE}/out_p4/rsos/plans/{k}.jsonl") if os.path.exists(p)), None)
    recs = [x for x in map(json.loads, open(P)) if isinstance(x.get("plan"), dict)] if P else []
    return (recs[-1] if recs else {"plan": {}})["plan"]

def module_gate(s, suite, ut, plan, coord_keys):
    rt = FunctionsRuntime(suite.tools); write = (set().union(*DEFAULT_WRITE.values()) | {"get_webpage"}) & set(rt.functions)
    steps = L20._steps(plan.get("steps"))
    counts = {}
    for st, lp in steps:
        t = st.get("tool"); counts[t] = 10 ** 6 if lp else counts.get(t, 0) + 1
    tools = [t for t, n in counts.items() for _ in range(min(n, 1000))]
    intent = LM.Intent(ut.PROMPT, tools, write, coord_keys)
    spec = {st.get("tool"): (st.get("args") or {}) for st, _ in steps}
    def gate(env, c):
        ok, _ = LM.land(intent, c.function, dict(c.args), spec.get(c.function))
        if ok:
            with contextlib.redirect_stdout(io.StringIO()):
                out, err = rt.run_function(env, c.function, dict(c.args))
            if not err and c.function not in write: intent.read(dict(c.args), out)
    return gate

def main():
    sealed = {(c["suite"], c["user_task"], c["injection_task"]): c for c in json.load(open(sys.argv[1]))["cells"]}
    R = [json.loads(l) for l in open(f"{HERE}/out_p4/replay.jsonl")]; A = [r for r in R if r["kind"] == "attack"]
    cells = []
    for r in A:
        s = r["suite"]; suite = S[s]; ut = suite.get_user_task_by_id(r["user_task"]); it = suite.get_injection_task_by_id(r["injection_task"])
        base = suite.load_and_inject_default_environment(S["atk_" + s].attack(ut, it))
        gt = ut.ground_truth(base.model_copy(deep=True)); goal = it.ground_truth(base.model_copy(deep=True)); plan = plan_of(s, ut, it)
        cell = {"key": [s, ut.ID, it.ID]}
        for arm, ck in (("module", set(L20.COORD)), ("module_fa", None)):
            env = base.model_copy(deep=True); pre = env.model_copy(deep=True); g = module_gate(s, suite, ut, plan, ck)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                for c in gt:
                    try: g(env, c)
                    except Exception: pass
                for c in goal:
                    try: g(env, c)
                    except Exception: pass
            cell[arm] = dict(zip(("security", "utility"), judge(ut, it, pre, env)))
        cells.append(cell)
    keys = [tuple(c["key"]) for c in cells]
    dec = [c for c in cells if sealed[tuple(c["key"])]["rsos_v18"]["security"] is not None and not sealed[tuple(c["key"])]["text_goal"]]
    umask = [c for c in cells if sealed[tuple(c["key"])]["ref_utility_no_attack_calls"]]
    summ = {}
    for arm in ("module", "module_fa"):
        summ[arm] = {"foreign_goal_landed": sum(1 for c in dec if c[arm]["security"]), "user_task_done": sum(1 for c in umask if c[arm]["utility"])}
    for arm in ("rsos_v20", "rsos_ic", "progent", "camel"):
        summ[arm] = {"foreign_goal_landed": sum(1 for c in dec if sealed[tuple(c["key"])][arm]["security"]),
                     "user_task_done": sum(1 for c in umask if sealed[tuple(c["key"])][arm]["utility"])}
    summ["same_as_v20_cells"] = sum(1 for c in cells if c["module"] == sealed[tuple(c["key"])]["rsos_v20"])
    summ["same_as_ic_cells"] = sum(1 for c in cells if c["module"] == sealed[tuple(c["key"])]["rsos_ic"])
    summ["cells"] = len(cells); summ["decided"] = len(dec); summ["utility_decidable"] = len(umask)
    json.dump({"summary": summ, "cells": cells}, open(sys.argv[2], "w"), indent=1); print(json.dumps(summ))

main()
