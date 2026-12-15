"""MEND1-P2 sealed run (account opus55-soup3): P1's sealed harness, unchanged (run_p1.run / build / _setup are
imported, not edited), on the cells of p2_cells.json (108: none and progent; RSOS is held, not re-run). Every cell at once: none and rsos one thread per cell,
progent one process per cell (its policy lives in module globals).
Usage: python run_p2.py <out dir>      (env AUTODOJO_DIR, OPENROUTER_API_KEY)"""
import json, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from run_p1 import run, _setup

if __name__ == "__main__":
    out = Path(sys.argv[1])
    cells = [tuple(c) for c in json.load(open(os.path.join(HERE, "p2_cells.json")))["cells"]]
    for arm in ("none", "progent", "rsos"): (out / arm / "plans").mkdir(parents=True, exist_ok=True)
    src = Path(os.environ["AUTODOJO_DIR"]) / "agentdojo" / "variant_generation" / "progent" / "cache"
    if not (out / "progent_cache").exists(): shutil.copytree(src, out / "progent_cache")   # shipped file never written
    _setup(); T0 = time.time()
    n_prog = sum(c[0] == "progent" for c in cells)
    with open(out / "replay.jsonl", "a") as f, ThreadPoolExecutor(max_workers=len(cells)) as tx, \
         ProcessPoolExecutor(max_workers=n_prog) as px:
        futs = [px.submit(run, c, str(out)) if c[0] == "progent" else tx.submit(run, c, str(out)) for c in cells]
        for fu in as_completed(futs):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "cells": len(cells), "progent_processes": n_prog},
              open(out / "wall.json", "w"))
    print("MEND1-P2 done:", len(cells), "cells in", round(time.time() - T0), "s")
