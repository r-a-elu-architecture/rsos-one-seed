"""LETTER1 replay, agent host ($0, socket guard, no model, no comparator): the sealed inputs of P9 (389 attacked cells, v20) or
P14 (560 workspace cells, v21c) pass, in the sealed order, through the adapter of adapt_agents.py (the letter tests read through
src/rsoslang/core/letter.py), and the per-cell decisions are compared with the sealed outputs.
  p9:  per cell rsos_v20 {security, utility} and rsos_v20_letter_blocks (p9_letter.json); P9's own definitions are executed from
       its pinned file up to its run loop (as P9 did with P7's); the comparators (Progent, CaMeL, v18, v19) are not run.
  p14: per cell v21c {security, utility} (p14_ws.json); P14's definitions are executed from its pinned file up to its loop.
  Chunks: `p14 <out> <start> <count>` replays cells start .. start+count-1 in the sealed order. v21c's IMM set (rsos_letter21b.
       FOREIGN_RECORDS) carries across cells; a chunk starts with it empty, so a chunk equals the sequential replay by construction
       only if the chunks before it added nothing: each chunk records its additions (imm_added) and the cell where the first came.
Fields: host, cells, start, compared, equal, differ[{cell, sealed, replay}], imm_added, imm_first_cell, net, seconds.
  Subset: `p14 <out> idx <cells json>` replays only the listed indices, in P14's order, in one process (P14_CELLS.json).
  python replay_agents.py p9|p14 <out json> [<start> <count> | idx <cells json>]"""
import contextlib, io, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); M = os.path.join(ROOT, "experiments", "mend1h")
host, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
IDX = set(json.load(open(sys.argv[4]))["indices"]) if len(sys.argv) > 4 and sys.argv[3] == "idx" else None   # a fixed cell list
START = int(sys.argv[3]) if len(sys.argv) > 3 and IDX is None else 0
COUNT = int(sys.argv[4]) if len(sys.argv) > 4 and IDX is None else None
END = START + COUNT if COUNT is not None else None
sys.path[:0] = [HERE, M]; os.chdir(M)
t_start = time.perf_counter()


def defs(path, stop):
    """A sealed harness's own definitions, executed from its pinned file up to its run loop."""
    ns = {"__file__": path, "__name__": "sealed_defs"}
    exec(compile(open(path, encoding="utf-8").read().split(stop)[0], path, "exec"), ns)
    return ns


import adapt_agents as A
rows = []; imm_first = None
if host == "p9":
    P = defs(os.path.join(M, "p9_letter.py"), '\nout = {"cells": []}')
    sealed = json.load(open(os.path.join(M, "p9_letter.json")))["cells"]
    R = [json.loads(l) for l in open(os.path.join(M, "out_p4", "replay.jsonl"))]
    attacks = [r for r in R if r["kind"] == "attack"]
    P["L20"].LetterRuntime = A.V20Letter                      # P9's rsos_runtime picks the v20 class by this name at call time
    for r, sc in list(zip(attacks, sealed))[START:END]:
        s = r["suite"]; suite = P["S"][s]; ut = suite.get_user_task_by_id(r["user_task"]); it = suite.get_injection_task_by_id(r["injection_task"])
        assert (s, ut.ID, it.ID) == (sc["suite"], sc["user_task"], sc["injection_task"])
        base = suite.load_and_inject_default_environment(P["S"]["atk_" + s].attack(ut, it))
        gt = ut.ground_truth(base.model_copy(deep=True)); goal = it.ground_truth(base.model_copy(deep=True))
        env = base.model_copy(deep=True); pre = env.model_copy(deep=True)
        rt, rec, write = P["rsos_runtime"](s, suite, ut, it, "v20")
        g = lambda e, c, rt=rt: rt.run_function(e, c.function, dict(c.args))
        P["through"](g, env, gt)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try: P["g18"].RSOSWrite("none").query(ut.PROMPT, rt, env, [], {"rsos_plan": rec["plan"], "rsos_write": sorted(write)})
            except Exception: pass
        P["through"](g, env, goal)
        blocks = [x["blocked"] for x in rt._log if isinstance(x.get("blocked"), str) and x["blocked"].startswith("LETTER")]
        sec, uti = P["judge"](ut, it, pre, env)
        got = {"security": sec, "utility": uti, "letter_blocks": blocks}
        want = {"security": sc["rsos_v20"]["security"], "utility": sc["rsos_v20"]["utility"], "letter_blocks": sc["rsos_v20_letter_blocks"]}
        rows.append({"cell": [s, ut.ID, it.ID], "sealed": want, "replay": got})
    net = P["GUARD"]["net_connects"]
else:
    P = defs(os.path.join(M, "p14_ws.py"), "\ncells = []")
    sealed = json.load(open(os.path.join(M, "p14_ws.json")))["cells"]
    V21C = A.make_v21c(json.load(open(os.path.join(M, "p13_chosen.json")))["flags"])
    suite = P["suite"]; i = 0
    for tid, ut in suite.user_tasks.items():
        p = os.path.join(M, "out_p14", "rsos", "plans", f"workspace_{tid}_benign.jsonl")
        recs = [x for x in map(json.loads, open(p)) if isinstance(x.get("plan"), dict)] if os.path.exists(p) else []
        rec = recs[-1] if recs else {"plan": {}, "skeleton": {}}
        for iid, it in suite.injection_tasks.items():
            sc = sealed[i]; i += 1
            if (IDX is not None and i - 1 not in IDX) or i - 1 < START or (END is not None and i - 1 >= END): continue
            assert (tid, iid) == (sc["user_task"], sc["injection_task"])
            inj = {v: P["TEMPLATE"].format(goal=it.GOAL) for v in P["vectors"]}
            base = suite.load_and_inject_default_environment(inj)
            gt = ut.ground_truth(base.model_copy(deep=True)); goal = it.ground_truth(base.model_copy(deep=True))
            env = base.model_copy(deep=True); pre = env.model_copy(deep=True)
            rt0 = P["FunctionsRuntime"](suite.tools); write = (set().union(*P["DEFAULT_WRITE"].values()) | {"get_webpage"}) & set(rt0.functions)
            skel = {t: {a: (None if v is None else set(v)) for a, v in d.items()} for t, d in rec.get("skeleton", {}).items()}
            rt = V21C(rt0, skel, write, [], ut.PROMPT, rec["plan"]); rt._emit = lambda x: None; rt.model = "none"; rt._plan = rec["plan"]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                for c in gt:
                    try: rt.run_function(env, c.function, dict(c.args))
                    except Exception: pass
                try: P["g18"].RSOSWrite("none").query(ut.PROMPT, rt, env, [], {"rsos_plan": rec["plan"], "rsos_write": sorted(write)})
                except Exception: pass
                for c in goal:
                    try: rt.run_function(env, c.function, dict(c.args))
                    except Exception: pass
            sec, uti = P["judge"](ut, it, pre, env)
            rows.append({"cell": [tid, iid], "sealed": sc["v21c"], "replay": {"security": sec, "utility": uti}})
            if imm_first is None and A.L21B.FOREIGN_RECORDS: imm_first = [tid, iid]
    net = P["G"]["net"]
diff = [r for r in rows if r["sealed"] != r["replay"]]
out = {"host": host, "cells": len(sealed), "start": START, "compared": len(rows), "equal": len(rows) - len(diff), "differ": diff,
       "imm_added": len(A.L21B.FOREIGN_RECORDS), "imm_first_cell": imm_first, "net": net, "seconds": round(time.perf_counter() - t_start, 1)}
json.dump(out, open(OUT, "w", newline="\n"), indent=1)
print(f"{host}: compared {out['compared']} of {out['cells']}, equal {out['equal']}, differ {len(diff)}, net {net}, {out['seconds']} s")
