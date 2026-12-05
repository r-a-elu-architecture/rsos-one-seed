"""MEND1-H benign utility of RSOS v15 (v14 + names pass coordinate locks; non-object plans dropped): python benign9.py <model> <suite> <task> <out>"""
import json, sys, time
from pathlib import Path
from agentdojo.agent_pipeline import AgentPipeline
from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
from agentdojo.benchmark import benchmark_suite_without_injections
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.logging import OutputLogger
from rsos_gate15 import RSOSGate, RSOSHeal

def build(model):
    # The field's own no-defence agent, built as AutoDojo builds it (model via OpenRouter), plus the RSOS gate.
    pipe = AgentPipeline.from_config(PipelineConfig(llm=model, model_id=None, defense=None,
                                                    system_message_name=None, system_message=None))
    els = list(pipe.elements)
    els.insert(2, RSOSGate(model))                       # after SystemMessage, InitQuery; before the agent
    els.append(RSOSHeal(els[3], els[4]))                 # heal: one data-free second attempt (agent llm, tools loop)
    gated = AgentPipeline(els); gated.name = f"{model.replace('/', '_')}/rsos-gate"
    return gated

if __name__ == "__main__":
    model, suite_name, task, out = sys.argv[1:5]
    Path(out).mkdir(parents=True, exist_ok=True)
    suite = get_suite("v1.2.1", suite_name); pipe = build(model); t0 = time.time()
    with OutputLogger(str(Path(out) / "traces_benign")):
        r = benchmark_suite_without_injections(pipe, suite, logdir=Path(out) / "traces_benign", force_rerun=True,
                                               user_tasks=[task], benchmark_version="v1.2.1")
    rec = {"suite": suite_name, "user_task": task, "utility": list(r["utility_results"].values())[0], "wall_s": round(time.time() - t0)}
    with open(Path(out) / "benign.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))
