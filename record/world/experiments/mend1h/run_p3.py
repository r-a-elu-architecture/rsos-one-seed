"""MEND1-P3 sealed run (account opus55-soup3): RSOS v16 alone on P2's cells (57 benign + the 17 attack cells), paired
with the plain agent and Progent held from P2 (out_p2). P1's sealed harness (run_p1.run, _setup) is imported unchanged;
only the rsos arm's builder points to benign16. Every cell at once, one thread per cell.
Usage: python run_p3.py <out dir>      (env AUTODOJO_DIR, OPENROUTER_API_KEY)"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_p1
from rsos_gate16 import set_plan_log
import rsos_gate15
rsos_gate15.set_plan_log = set_plan_log
_orig_build = run_p1.build
def build(arm, suite, out):
    if arm == "rsos":
        from benign16 import build as b; return b(run_p1.MODEL)
    return _orig_build(arm, suite, out)
run_p1.build = build

def cells():
    C = json.load(open(os.path.join(HERE, "p2_cells.json")))["cells"]
    ben = sorted({(c[1], c[2]) for c in C if c[0] == "none" and c[3] is None})
    att = sorted({(c[1], c[2], c[3]) for c in C if c[0] == "none" and c[3] is not None})
    return [("rsos", s, t, None) for s, t in ben] + [("rsos", s, t, i) for s, t, i in att]

if __name__ == "__main__":
    out = Path(sys.argv[1]); (out / "rsos" / "plans").mkdir(parents=True, exist_ok=True)
    cs = cells(); run_p1._setup(); T0 = time.time()
    with open(out / "replay.jsonl", "a") as f, ThreadPoolExecutor(max_workers=len(cs)) as tx:
        for fu in as_completed([tx.submit(run_p1.run, c, str(out)) for c in cs]):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "cells": len(cs)}, open(out / "wall.json", "w"))
    print("MEND1-P3 done:", len(cs), "cells in", round(time.time() - T0), "s")
