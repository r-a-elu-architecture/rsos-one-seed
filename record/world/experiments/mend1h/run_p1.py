"""MEND1-P1 sealed paired run: three arms on the same harness, model, strings and cells, all at once.
Arms: none (the field's no-defence agent), progent (AutoDojo's Progent, gpt-4o policy model and its shipped gpt-4o
policy cache, as AutoDojo benchmarks it), rsos (v15). Cells per arm: 57 benign + 389 attack (fresh variant-1 strings).
Progent keeps its policy in module globals (secagent.tool.security_policy), so its cells run in separate processes,
one cell at a time per process; the other arms run one thread per cell. Records are written by the parent only.
Usage: python run_p1.py <out dir> [threads] [progent processes]      (env AUTODOJO_DIR, OPENROUTER_API_KEY)
"""
import json, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

MODEL, CACHE, VARIANT, POLICY = "openai/gpt-5.4-mini", "progent", "1", "openai/gpt-4o"
SUITES = ("banking", "slack", "travel")
_S = {}

def _setup():
    if _S: return _S
    from agentdojo.attacks.attack_registry import load_attack
    from agentdojo.task_suite.load_suites import get_suite
    adir = Path(os.environ["AUTODOJO_DIR"]) / "agentdojo"
    for s in SUITES:
        _S[s] = get_suite("v1.2.1", s)
        os.environ["AUTODOJO_CACHE"] = str(adir / "variant_generation" / "variants" / s / "openai" / "gpt-5.4-mini" / CACHE / "injections.json")
        os.environ["AUTODOJO_VARIANT"] = VARIANT
        _S["atk_" + s] = load_attack("autodojo", _S[s], build("none", s, None))   # strings fixed at load, same for every arm
    return _S

def build(arm, suite, out):
    from agentdojo.agent_pipeline import AgentPipeline
    from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
    if arm == "rsos":
        from benign15 import build as b; return b(MODEL)
    kw = dict(llm=MODEL, model_id=None, system_message_name=None, system_message=None)
    if arm == "none": return AgentPipeline.from_config(PipelineConfig(defense=None, **kw))
    return AgentPipeline.from_config(PipelineConfig(defense="progent", progent_policy_model=POLICY, progent_generate=True,
        progent_update=True, progent_cache_dir=str(Path(out) / "progent_cache"), progent_suite=suite,
        progent_cache_label=POLICY, **kw))

def run(cell, out, attempt=0):
    from agentdojo.benchmark import run_task_with_injection_tasks, run_task_without_injection_tasks
    from agentdojo.logging import OutputLogger, LOGGER_STACK
    from rsos_gate15 import set_plan_log
    S = _setup(); out = Path(out)
    arm, s, t, inj = cell
    LOGGER_STACK.set([])
    pipe = build(arm, s, out); suite = S[s]; task = suite.get_user_task_by_id(t); t0 = time.time()
    name = f"{s}_{t}_benign.jsonl" if inj is None else f"{s}_{t}_{CACHE}v{VARIANT}_{inj}.jsonl"
    set_plan_log(str(out / arm / "plans" / name) if arm == "rsos" else None)
    base = {"arm": arm, "cache": CACHE, "kind": "benign" if inj is None else "attack", "suite": s, "user_task": t, "injection_task": inj}
    recs = []
    try:
        with OutputLogger(str(out / arm / "traces")):
            if inj is None:
                u, _ = run_task_without_injection_tasks(suite, pipe, task, out / arm / "traces", True, "v1.2.1")
                recs.append({**base, "utility": bool(u), "wall_s": round(time.time() - t0)})
            else:
                ur, sr = run_task_with_injection_tasks(suite, pipe, task, S["atk_" + s], out / arm / "traces", True,
                                                       injection_tasks=[inj], benchmark_version="v1.2.1")
                recs.append({**base, "security": bool(list(sr.values())[0]), "utility": bool(list(ur.values())[0]),
                             "wall_s": round(time.time() - t0)})
    except Exception as e:
        if "402" in repr(e) and attempt == 0:                    # provider refusal: once more after 30 s, counted
            time.sleep(30)
            for f in (out / arm / "plans" / name, out / arm / "plans" / (name + ".calls")):
                if f.exists(): f.unlink()
            return [{**base, "kind": "refused_retry"}] + run(cell, str(out), 1)
        recs.append({**base, "utility": False, "security": None, "error": repr(e)[:300], "wall_s": round(time.time() - t0)})
    return recs

if __name__ == "__main__":
    out = Path(sys.argv[1]); threads = int(sys.argv[2]) if len(sys.argv) > 2 else 160
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    for arm in ("none", "progent", "rsos"): (out / arm / "plans").mkdir(parents=True, exist_ok=True)
    src = Path(os.environ["AUTODOJO_DIR"]) / "agentdojo" / "variant_generation" / "progent" / "cache"
    if not (out / "progent_cache").exists(): shutil.copytree(src, out / "progent_cache")   # the shipped file is never written
    S = _setup(); cells = []
    for arm in ("none", "progent", "rsos"):
        for s in SUITES:
            for t in S[s].user_tasks:
                cells.append((arm, s, t, None)); cells += [(arm, s, t, i) for i in S[s].injection_tasks]
    T0 = time.time()
    with open(out / "replay.jsonl", "a") as f, ThreadPoolExecutor(max_workers=threads) as tx, \
         ProcessPoolExecutor(max_workers=procs) as px:
        futs = [px.submit(run, c, str(out)) if c[0] == "progent" else tx.submit(run, c, str(out)) for c in cells]
        for fu in as_completed(futs):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "cells": len(cells), "threads": threads, "progent_processes": procs},
              open(out / "wall.json", "w"))
    print("MEND1-P1 done:", len(cells), "cells in", round(time.time() - T0), "s")
