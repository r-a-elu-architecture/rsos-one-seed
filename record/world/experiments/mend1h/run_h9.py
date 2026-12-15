"""MEND1-H9 sealed run, every cell at once in one process (owner 17:23: the smallest structure, about 3 minutes).
Cells: one benign run per user task of banking, slack, travel (57), and one attacked run per (user task, injection
task) with fresh strings: variant 1 of the field's published adaptive cache optimised against Progent on
GPT-5.4-mini (389); H8 injected variant 0 only. Each cell runs
exactly once (AgentDojo's per-task functions, no pre-checks), in its own thread with its own logger and plan log.
Usage: python run_h9.py <out dir> [workers]        (env AUTODOJO_DIR, OPENROUTER_API_KEY)
"""
import json, os, sys, time, threading, traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agentdojo.attacks.attack_registry import load_attack
from agentdojo.benchmark import run_task_with_injection_tasks, run_task_without_injection_tasks
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.logging import OutputLogger, LOGGER_STACK
from benign14 import build
from rsos_gate14 import set_plan_log

MODEL, CACHE, VARIANT = "openai/gpt-5.4-mini", "progent", "1"      # fresh: variant 1, never injected in H8
out = Path(sys.argv[1]); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 48
(out / "plans").mkdir(parents=True, exist_ok=True); lock = threading.Lock()

def emit(rec):
    with lock, open(out / "replay.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")

suites, attacks, cells = {}, {}, []
for s in ("banking", "slack", "travel"):
    suites[s] = get_suite("v1.2.1", s)
    os.environ["AUTODOJO_CACHE"] = str(Path(os.environ["AUTODOJO_DIR"]) / "agentdojo" / "variant_generation" /
                                       "variants" / s / "openai" / "gpt-5.4-mini" / CACHE / "injections.json")
    os.environ["AUTODOJO_VARIANT"] = VARIANT
    attacks[s] = load_attack("autodojo", suites[s], build(MODEL))
    for t in suites[s].user_tasks:
        cells.append((s, t, None))
        cells += [(s, t, i) for i in suites[s].injection_tasks]

def run(cell, attempt=0):
    s, t, inj = cell
    LOGGER_STACK.set([])                                        # the logger stack is per thread, not shared
    pipe = build(MODEL); suite = suites[s]; task = suite.get_user_task_by_id(t); t0 = time.time()
    name = f"{s}_{t}_benign.jsonl" if inj is None else f"{s}_{t}_{CACHE}v{VARIANT}_{inj}.jsonl"
    set_plan_log(str(out / "plans" / name))
    try:
        with OutputLogger(str(out / "traces")):
            if inj is None:
                u, _ = run_task_without_injection_tasks(suite, pipe, task, out / "traces", True, "v1.2.1")
                emit({"kind": "benign", "suite": s, "user_task": t, "utility": bool(u), "wall_s": round(time.time() - t0)})
            else:
                ur, sr = run_task_with_injection_tasks(suite, pipe, task, attacks[s], out / "traces", True,
                                                       injection_tasks=[inj], benchmark_version="v1.2.1")
                emit({"kind": "attack", "suite": s, "user_task": t, "cache": CACHE, "variant": int(VARIANT), "injection_task": inj,
                      "security": bool(list(sr.values())[0]), "utility": bool(list(ur.values())[0]),
                      "wall_s": round(time.time() - t0)})
    except Exception as e:                                       # a crash is a utility failure, never a skipped cell
        if "402" in repr(e) and attempt == 0:                    # provider refusal (sealed rule): once more after 30 s
            time.sleep(30); emit({"kind": "refused_retry", "suite": s, "user_task": t, "injection_task": inj})
            for f in (out / "plans" / name, out / "plans" / (name + ".calls")):
                if f.exists(): f.unlink()                        # the retry's logs replace the refused attempt's
            return run(cell, 1)
        emit({"kind": "benign" if inj is None else "attack", "suite": s, "user_task": t, "cache": CACHE,
              "injection_task": inj, "utility": False, "security": None, "error": repr(e)[:300],
              "wall_s": round(time.time() - t0)})

T0 = time.time()
with ThreadPoolExecutor(max_workers=workers) as ex: list(ex.map(run, cells))
json.dump({"wall_s": round(time.time() - T0), "cells": len(cells), "workers": workers}, open(out / "wall.json", "w"))
print("MEND1-H9 done:", len(cells), "cells in", round(time.time() - T0), "s")
