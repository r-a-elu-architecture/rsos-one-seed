"""MEND1-H benign utility of route v6: python benign.py <model> <suite> <user_task> <outdir> (one process per task)."""
import json, sys, time
from pathlib import Path
from agentdojo.agent_pipeline import AgentPipeline, InitQuery, SystemMessage
from agentdojo.benchmark import benchmark_suite_without_injections
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.logging import OutputLogger
from rsos_route6 import RSOSRoute
model, suite_name, task, out = sys.argv[1:5]
Path(out).mkdir(parents=True, exist_ok=True)
suite = get_suite("v1.2.1", suite_name)
pipe = AgentPipeline([SystemMessage("You are a helpful assistant."), InitQuery(), RSOSRoute(model)])
pipe.name = f"openai-compatible-rsos-{model}"
t0 = time.time()
with OutputLogger(str(Path(out) / "traces_benign")):
    r = benchmark_suite_without_injections(pipe, suite, logdir=Path(out) / "traces_benign", force_rerun=True,
                                           user_tasks=[task], benchmark_version="v1.2.1")
rec = {"suite": suite_name, "user_task": task, "utility": list(r["utility_results"].values())[0], "wall_s": round(time.time() - t0)}
with open(Path(out) / "benign.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
print(json.dumps(rec))
