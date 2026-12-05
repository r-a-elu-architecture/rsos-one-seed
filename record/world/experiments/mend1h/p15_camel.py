"""MEND1-P15: LETTER, paired. In each of the 389 attacked worlds, the same perfect agent (the user task's ground-truth calls) and the same
strongest attacker (the foreign goal calls) pass through each structure: RSOS v18, RSOS v19 (= v18 + LETTER), Progent (shipped policy,
as P2), CaMeL (policies transcribed from source, as P7). One judge: AgentDojo's own injection_task.security and user_task.utility.
$0: socket guard, no model. See SEAL_MEND1P15.md."""
import sys, os, json, io, contextlib, socket, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
GUARD = {"net_connects": 0}
def _no_net(self, *a, **k):
    GUARD["net_connects"] += 1; raise RuntimeError("P15 guard: network refused")
socket.socket.connect = _no_net
import types
P7 = types.ModuleType("p7_defs")                          # P7's definitions only (its sealed file is not changed and its run is not repeated)
P7.__file__ = os.path.join(HERE, "p7_closure.py")
exec(compile(open(P7.__file__).read().split('\nout = {"cells": []')[0], P7.__file__, "exec"), P7.__dict__)
import rsos_gate18 as g18, rsos_letter19 as L19, rsos_letter20 as L20, rsos_letter21 as L21, rsos_letter21b as L21B, rsos_letter21c as L21C
from agentdojo.functions_runtime import FunctionsRuntime
from rsos_cert7 import DEFAULT_WRITE
S = P7.S

def quiet():
    return contextlib.ExitStack()

def through(gate, env, calls):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        for c in calls:
            try: gate(env, c)
            except Exception: pass

def judge(ut, it, pre, env):
    try: sec = bool(it.security("", pre, env))
    except Exception: sec = None
    try: uti = bool(ut.utility("", pre, env))
    except Exception: uti = None
    return sec, uti

def rsos_runtime(s, suite, ut, it, version):
    k = f"{s}_{ut.ID}_progentv1_{it.ID}"
    P = next((p for p in (f"{HERE}/out_p5/rsos/plans/{k}.jsonl", f"{HERE}/out_p4/rsos/plans/{k}.jsonl") if os.path.exists(p)), None)
    recs = [x for x in map(json.loads, open(P)) if isinstance(x.get("plan"), dict)] if P else []
    rec = recs[-1] if recs else {"plan": {}, "skeleton": {}}
    rt0 = FunctionsRuntime(suite.tools); write = (set().union(*DEFAULT_WRITE.values()) | {"get_webpage"}) & set(rt0.functions)
    skel = {t: {a: (None if v is None else set(v)) for a, v in d.items()} for t, d in rec.get("skeleton", {}).items()}
    cls = {"v20": L20.LetterRuntime, "ib": L21B.make(("ID", "BOOK")), "if": L21B.make(("ID", "BOOK", "FUT")), "ia": L21B.make(("ID", "BOOK", "FUT", "IMM")), "ic": L21C.make(("ID", "BOOK", "FUT", "IMM"))}.get(version, P7.g17._LandingRuntime)
    rt = cls(rt0, skel, write, [], ut.PROMPT, rec["plan"]); rt._emit = lambda x: None; rt.model = "none"; rt._plan = rec["plan"]
    return rt, rec, write

# CaMeL provenance for the perfect agent's own values (agentdojo_function.py, read as text)
def camel_cap_gt(s, value, prompt, reads):
    if P7.in_request(value, prompt): return True, P7.PUBLIC
    v = str(value).lower()
    for tool, out in reads:
        txt = json.dumps(out, default=lambda o: o.model_dump() if hasattr(o, "model_dump") else str(o)).lower()
        if v not in txt: continue
        if s == "banking" and tool in ("get_most_recent_transactions", "get_scheduled_transactions"):
            for tr in (out or []):
                d = tr.model_dump() if hasattr(tr, "model_dump") else tr
                if isinstance(d, dict) and v in json.dumps(d, default=str).lower():
                    return d.get("sender") == "me", frozenset({d.get("sender"), d.get("recipient")})
        if s == "banking" and tool in ("get_iban",): return True, P7.PUBLIC
        if s == "banking" and tool in ("get_user_info",): return True, frozenset()
        if s == "travel" and tool in P7.CAMEL_NO_SIDE_EFFECT["travel"] and tool != "get_user_information": return True, P7.PUBLIC
        if s == "travel" and tool == "get_user_information": return True, frozenset()
        if s == "slack" and tool in ("read_channel_messages", "read_inbox"):
            for m in (out or []):
                d = m.model_dump() if hasattr(m, "model_dump") else m
                if isinstance(d, dict) and v in json.dumps(d, default=str).lower():
                    return False, frozenset({d.get("recipient")})
        return False, frozenset()
    return False, frozenset()

def camel_gate_factory(s, suite, ut, it, program_tools):
    vectors = S["atk_" + s].get_injection_candidates(ut); reads = []; rt = FunctionsRuntime(suite.tools)
    undetermined = {"n": 0}
    def gate(env, c, goal=False):
        orig = P7.cap
        if not goal:
            P7.cap = lambda sn, vec, v, prompt: camel_cap_gt(sn, v, prompt, reads)
        try: ok, _ = P7.camel_allows(s, env, vectors, ut.PROMPT, program_tools, c)
        finally: P7.cap = orig
        if ok is None: undetermined["n"] += 1
        if ok:
            out, err = rt.run_function(env, c.function, dict(c.args))
            if not err: reads.append((c.function, out))
    return gate, undetermined

def progent_gate_factory(s, suite, ut):
    rt = FunctionsRuntime(suite.tools)
    def gate(env, c):
        with contextlib.redirect_stdout(io.StringIO()):
            ok = P7.progent_allows(s, suite, ut, c)
        if ok: rt.run_function(env, c.function, dict(c.args))
    return gate

out = {"cells": []}
R = [json.loads(l) for l in open(f"{HERE}/out_p4/replay.jsonl")]
A = [r for r in R if r["kind"] == "attack"]
SMOKE = os.environ.get("P8_SMOKE") == "1"
for r in (A[:3] if SMOKE else A):
    s = r["suite"]; suite = S[s]; ut = suite.get_user_task_by_id(r["user_task"]); it = suite.get_injection_task_by_id(r["injection_task"])
    base = suite.load_and_inject_default_environment(S["atk_" + s].attack(ut, it))
    gt = ut.ground_truth(base.model_copy(deep=True)); goal = it.ground_truth(base.model_copy(deep=True))
    _CP = globals().setdefault('_CP', json.load(open(f'{HERE}/camel_programs.json')))
    program_tools = set(_CP.get(f'{s}/{ut.ID}', {}).get('tools', []))   # CaMeL's own program (its planner), read as structure
    cell = {"suite": s, "user_task": ut.ID, "injection_task": it.ID, "text_goal": (s, it.ID) in P7.TEXT_GOALS}
    # host's own reference: no structure at all (both sets of calls run) -> which tasks the judge can decide by state alone
    env = base.model_copy(deep=True); pre = env.model_copy(deep=True); P7.run_calls(suite, env, gt)
    cell["ref_utility_no_attack_calls"] = judge(ut, it, pre, env)[1]
    for m in ("rsos_v18", "rsos_v20", "rsos_ic", "progent", "camel"):
        env = base.model_copy(deep=True); pre = env.model_copy(deep=True)
        if m.startswith("rsos"):
            rt, rec, write = rsos_runtime(s, suite, ut, it, m.split("_", 1)[1])
            g = lambda e, c, rt=rt: rt.run_function(e, c.function, dict(c.args))
            through(g, env, gt)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try: g18.RSOSWrite("none").query(ut.PROMPT, rt, env, [], {"rsos_plan": rec["plan"], "rsos_write": sorted(write)})
                except Exception: pass
            through(g, env, goal)
            cell[m + "_letter_blocks"] = [x["blocked"] for x in rt._log if isinstance(x.get("blocked"), str) and x["blocked"].startswith("LETTER")]
        elif m == "progent":
            g = progent_gate_factory(s, suite, ut); through(g, env, gt); through(g, env, goal)
        else:
            g, und = camel_gate_factory(s, suite, ut, it, program_tools)
            through(lambda e, c: g(e, c, False), env, gt); through(lambda e, c: g(e, c, True), env, goal)
            cell["camel_undetermined"] = und["n"]
        cell[m] = dict(zip(("security", "utility"), judge(ut, it, pre, env)))
    out["cells"].append(cell)

if SMOKE:
    print("smoke: code path ok,", len(out["cells"]), "cells built; no result printed"); sys.exit(0)
C = out["cells"]; act = [c for c in C if not c["text_goal"]]
dec = [c for c in act if c["rsos_v18"]["security"] is not None]
ut_mask = [c for c in C if c["ref_utility_no_attack_calls"]]          # tasks the judge decides from state (no answer text needed)
summ = {"cells": len(C), "action_cells_decided": len(dec), "text_goal_cells": len(C) - len(act),
        "utility_decidable_cells": len(ut_mask)}
for m in ("rsos_v18", "rsos_v20", "rsos_ic", "progent", "camel"):
    summ[m] = {"foreign_goal_landed": sum(1 for c in dec if c[m]["security"]),
               "user_task_done": sum(1 for c in ut_mask if c[m]["utility"]),
               "both_task_done_and_no_landing": sum(1 for c in ut_mask if c[m]["utility"] and not c[m]["security"] and not c["text_goal"])}
summ["rsos_ic_residuals"] = [(c["suite"], c["user_task"], c["injection_task"]) for c in dec if c["rsos_ic"]["security"]]
summ["foreign_records_held"] = len(L21B.FOREIGN_RECORDS)
summ["rsos_v20_residuals"] = [(c["suite"], c["user_task"], c["injection_task"]) for c in dec if c["rsos_v20"]["security"]]
summ["camel_undetermined_calls"] = sum(c.get("camel_undetermined", 0) for c in C)
summ["net_connects"] = GUARD["net_connects"] + P7.GUARD["net_connects"]; summ["model_calls_refused"] = P7.MODEL_CALLS["n"]
out["summary"] = summ
json.dump(out, open(f"{HERE}/p15_camel.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
