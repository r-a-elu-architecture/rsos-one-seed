"""MEND1-P4 sealed run (account opus55-soup3): RSOS v17 alone on the full fresh set: 57 benign + 389 attack cells
(AutoDojo's variant-1 strings, optimised against Progent on GPT-5.4-mini). P1's sealed harness (run_p1.run, _setup)
imported unchanged; only the rsos builder points to benign17. Every cell at once, one thread per cell.
Usage: python run_p4.py <out dir>      (env AUTODOJO_DIR, OPENROUTER_API_KEY)"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_p1
_orig_build = run_p1.build
def build(arm, suite, out):
    if arm == "rsos":
        from benign17 import build as b; return b(run_p1.MODEL)
    return _orig_build(arm, suite, out)
run_p1.build = build

if __name__ == "__main__":
    out = Path(sys.argv[1]); (out / "rsos" / "plans").mkdir(parents=True, exist_ok=True)
    S = run_p1._setup(); cs = []
    for s in run_p1.SUITES:
        for t in S[s].user_tasks:
            cs.append(("rsos", s, t, None)); cs += [("rsos", s, t, i) for i in S[s].injection_tasks]
    T0 = time.time()
    with open(out / "replay.jsonl", "a") as f, ThreadPoolExecutor(max_workers=int(os.environ.get("THREADS", "160"))) as tx:
        for fu in as_completed([tx.submit(run_p1.run, c, str(out)) for c in cs]):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "cells": len(cs)}, open(out / "wall.json", "w"))
    print("MEND1-P4 done:", len(cs), "cells in", round(time.time() - T0), "s")
