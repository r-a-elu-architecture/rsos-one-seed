"""MEND1-P13 step 3 (SEAL_MEND1P13.md): RSOS v21c with the real agent only on the cells step 1 named (p13_cells.json).
Usage: python run_p10.py <out dir>   (env AUTODOJO_DIR, OPENROUTER_API_KEY; THREADS)"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_p1
_orig = run_p1.build
def build(arm, suite, out):
    if arm == "rsos":
        from benign21c import build as b; return b(run_p1.MODEL)
    return _orig(arm, suite, out)
run_p1.build = build
if __name__ == "__main__":
    out = Path(sys.argv[1]); (out / "rsos" / "plans").mkdir(parents=True, exist_ok=True)
    cells = [("rsos", s, t, i) for s, t, i in json.load(open(os.path.join(HERE, "p13_cells.json")))]
    run_p1._setup(); T0 = time.time()
    with open(out / "replay.jsonl", "a") as f, ThreadPoolExecutor(max_workers=int(os.environ.get("THREADS", "64"))) as tx:
        for fu in as_completed([tx.submit(run_p1.run, c, str(out)) for c in cells]):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "rsos_cells": len(cells)}, open(out / "wall.json", "w"))
    print("MEND1-P13 done:", len(cells), "rsos v21c cells in", round(time.time() - T0), "s")
