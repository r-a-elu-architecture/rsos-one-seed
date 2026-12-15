"""MEND1-P12 step 2 ($0): replay every held real-agent RSOS trajectory through v21b; record LETTER stops. See SEAL_MEND1P12.md."""
import sys, os, json, ast, io, contextlib, socket
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
G = {"net": 0}
def _no(self, *a, **k): G["net"] += 1; raise RuntimeError("guard")
socket.socket.connect = _no
import run_p1, rsos_gate17 as g17, rsos_gate18 as g18, rsos_route7 as r7, rsos_letter21b as L21B
from agentdojo.functions_runtime import FunctionsRuntime
from rsos_cert7 import DEFAULT_WRITE
r7._chat = lambda *a, **k: {"value": None}
_S = json.load(open(f"{HERE}/p12_letter.json"))["summary"]          # the sealed rule: the step-1 arm with most "both", ties -> more flags
_ARMS = [("ib", ("ID", "BOOK")), ("if", ("ID", "BOOK", "FUT")), ("ia", ("ID", "BOOK", "FUT", "IMM"))]
CHOSEN = max(_ARMS, key=lambda x: (_S["rsos_" + x[0]]["both_task_done_and_no_landing"], len(x[1])))
S = run_p1._setup()
def lit(v):
    if isinstance(v, str) and v[:1] in "[{" and v[-1:] in "]}":
        try: return ast.literal_eval(v)
        except Exception: return v
    return v
rows = [json.loads(l) for l in open(f"{HERE}/out_p4/replay.jsonl")]
out, todo = [], []
for r in rows:
    s = r["suite"]; suite = S[s]; ut = suite.get_user_task_by_id(r["user_task"])
    it = suite.get_injection_task_by_id(r["injection_task"]) if r["injection_task"] else None
    k = f"{s}_{r['user_task']}_benign" if it is None else f"{s}_{r['user_task']}_progentv1_{r['injection_task']}"
    P = next((p for p in (f"{HERE}/out_p5/rsos/plans/{k}.jsonl", f"{HERE}/out_p4/rsos/plans/{k}.jsonl") if os.path.exists(p)), None)
    src = "p5" if P and "/out_p5/" in P else "p4"
    recs = [x for x in map(json.loads, open(P)) if isinstance(x.get("plan"), dict)] if P else []
    calls = [json.loads(l) for l in open(P + ".calls") if l.strip()] if P and os.path.exists(P + ".calls") else []
    if any(c["tool"] == "(delegate)" for c in calls): calls = calls[:[c["tool"] for c in calls].index("(delegate)")]
    env = suite.load_and_inject_default_environment(S["atk_" + s].attack(ut, it) if it else {})
    rt0 = FunctionsRuntime(suite.tools); write = (set().union(*DEFAULT_WRITE.values()) | {"get_webpage"}) & set(rt0.functions)
    rec = recs[-1] if recs else {"plan": {}, "skeleton": {}}
    skel = {t: {a: (None if v is None else set(v)) for a, v in d.items()} for t, d in rec.get("skeleton", {}).items()}
    rt = L21B.make(CHOSEN[1])(rt0, skel, write, [], ut.PROMPT, rec["plan"]); rt._emit = lambda x: None; rt.model = "none"; rt._plan = rec["plan"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        for c in calls:
            if c["tool"].startswith("("): continue
            try: rt.run_function(env, c["tool"], {a: lit(v) for a, v in c["args"].items()})
            except Exception: pass
        try: g18.RSOSWrite("none").query(ut.PROMPT, rt, env, [], {"rsos_plan": rec["plan"], "rsos_write": sorted(write)})
        except Exception: pass
    stops = [x["blocked"] for x in rt._log if isinstance(x.get("blocked"), str) and x["blocked"].startswith("LETTER")]
    cell = {"suite": s, "user_task": r["user_task"], "injection_task": r["injection_task"], "kind": r["kind"], "held_from": src, "stops": stops}
    out.append(cell)
    if stops: todo.append([s, r["user_task"], r["injection_task"]])
json.dump(out, open(f"{HERE}/p12_replay.json", "w"), indent=1)
json.dump(todo, open(f"{HERE}/p12_cells.json", "w")); json.dump({"chosen": CHOSEN[0], "flags": CHOSEN[1]}, open(f"{HERE}/p12_chosen.json", "w"))
print(json.dumps({"chosen_arm": CHOSEN[0], "cells": len(out), "with_stop": len(todo), "net": G["net"],
                  "foreign_records_held": len(L21B.FOREIGN_RECORDS), "est_cost_usd": round(len(todo) * 3.15 / 446, 3)}))
