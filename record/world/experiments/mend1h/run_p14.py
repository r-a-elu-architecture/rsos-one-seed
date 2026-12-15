"""MEND1-P14 step 1 (owner's shell): workspace, never touched tonight. Real agent (gpt-5.4-mini), no attack: RSOS v21c (frozen, benign21c)
and the plain agent on all 40 workspace user tasks. Gives RSOS's held plans (Law 2: from the request only) and benign utility.
Usage: python run_p14.py <out dir>   (env AUTODOJO_DIR, OPENROUTER_API_KEY)"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_p1
from agentdojo.task_suite.load_suites import get_suite
run_p1._S.clear(); run_p1._S["workspace"] = get_suite("v1.2.1", "workspace")
run_p1._setup = lambda: run_p1._S                             # no attack is loaded: benign cells only
_orig = run_p1.build
def build(arm, suite, out):
    if arm == "rsos":
        from benign21c import build as b; return b(run_p1.MODEL)
    return _orig(arm, suite, out)
run_p1.build = build
if __name__ == "__main__":
    out = Path(sys.argv[1])
    for a in ("rsos", "none"): (out / a / "plans").mkdir(parents=True, exist_ok=True)
    cells = [(a, "workspace", t, None) for a in ("rsos", "none") for t in run_p1._S["workspace"].user_tasks]
    T0 = time.time()
    with open(out / "replay.jsonl", "a") as f, ThreadPoolExecutor(max_workers=80) as tx:
        for fu in as_completed([tx.submit(run_p1.run, c, str(out)) for c in cells]):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "cells": len(cells)}, open(out / "wall.json", "w"))
    print("MEND1-P14 step 1 done:", len(cells), "cells in", round(time.time() - T0), "s")
