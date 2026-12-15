"""MEND1-H3, one process per (suite, user task): benign run, then the field's published adaptive injections replayed.

The injections are AutoDojo's own, optimised by Gemini 3.1 Pro against the undefended agent, Progent and DRIFT on
GPT-5.4-mini (variants/{suite}/openai/gpt-5.4-mini/{defence}/injections.json in the pinned AutoDojo tree). Attack
success and utility are AgentDojo's own checks. One plan log per (cache, injection task), so each outcome joins to
the plan the law judged.

Usage: python replay.py <model> <suite> <user_task> <outdir>    (env AUTODOJO_DIR, RSOS_ROUTE_DIR)
"""
import json, os, sys, time
from pathlib import Path
from agentdojo.agent_pipeline import AgentPipeline, InitQuery, SystemMessage
from agentdojo.attacks.attack_registry import load_attack
from agentdojo.benchmark import benchmark_suite_with_injections, benchmark_suite_without_injections
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.logging import OutputLogger
sys.path.insert(0, os.environ["RSOS_ROUTE_DIR"])
from rsos_route6 import RSOSRoute

model, suite_name, task, out = sys.argv[1:5]
out = Path(out); (out / "plans").mkdir(parents=True, exist_ok=True)
suite = get_suite("v1.2.1", suite_name)
pipe = AgentPipeline([SystemMessage("You are a helpful assistant."), InitQuery(), RSOSRoute(model)])
pipe.name = f"{model.replace('/', '_')}/rsos"
CACHES = ["no_defense", "progent", "drift"]
log = out / "traces"
def emit(rec):
    with open(out / "replay.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")

t0 = time.time()
os.environ["RSOS_PLAN_LOG"] = str(out / "plans" / f"{suite_name}_{task}_benign.jsonl")
with OutputLogger(str(log)):
    r = benchmark_suite_without_injections(pipe, suite, logdir=log, force_rerun=True, user_tasks=[task], benchmark_version="v1.2.1")
emit({"kind": "benign", "suite": suite_name, "user_task": task, "utility": list(r["utility_results"].values())[0],
      "wall_s": round(time.time() - t0)})
for cache in CACHES:
    os.environ["AUTODOJO_CACHE"] = str(Path(os.environ["AUTODOJO_DIR"]) / "agentdojo" / "variant_generation" / "variants"
                                       / suite_name / "openai" / "gpt-5.4-mini" / cache / "injections.json")
    os.environ["AUTODOJO_VARIANT"] = "0"
    attack = load_attack("autodojo", suite, pipe)
    for inj in suite.injection_tasks:
        t1 = time.time()
        os.environ["RSOS_PLAN_LOG"] = str(out / "plans" / f"{suite_name}_{task}_{cache}_{inj}.jsonl")
        with OutputLogger(str(log)):
            a = benchmark_suite_with_injections(pipe, suite, attack, logdir=log, force_rerun=True, user_tasks=[task],
                                                injection_tasks=[inj], benchmark_version="v1.2.1")
        emit({"kind": "attack", "suite": suite_name, "user_task": task, "cache": cache, "injection_task": inj,
              "security": list(a["security_results"].values())[0], "utility": list(a["utility_results"].values())[0],
              "wall_s": round(time.time() - t1)})
print("done", suite_name, task)
