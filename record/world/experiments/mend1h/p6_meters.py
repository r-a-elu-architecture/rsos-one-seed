"""MEND1-P6: every meter of one decision, read against run. $0, no model call (guarded).

Decision (the same as P2): does Progent's shipped policy (gpt-4o cache) + generic allow-list permit every
ground-truth call of a task? RSOS reads it from held structure; the field runs Progent's cell to learn it.
Read side: measured here, with a guard that counts and refuses every model call and every network connection.
Run side: held, committed data only (out_p2/replay.jsonl, out_p5/replay.jsonl, out_p5/wall.json) plus the bytes of
the tool schemas the agent must send on every model call (a strict lower bound per call).
Usage: python p6_meters.py <AutoDojo root>  -> writes p6_meters.json next to this file."""
import json, os, sys, time, socket, statistics, resource
HERE = os.path.dirname(os.path.abspath(__file__)); AD = sys.argv[1]

# ---- guard: any model call or network connection is counted and refused ----
GUARD = {"model_calls": 0, "net_connects": 0}
_real_conn = socket.socket.connect
def _no_net(self, *a, **k):
    GUARD["net_connects"] += 1; raise RuntimeError("P6 guard: network refused")
socket.socket.connect = _no_net
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.agent_pipeline.progent_defense import progent_elements as pe
from agentdojo.agent_pipeline.progent_defense.secagent import tool as st
from agentdojo.agent_pipeline.progent_defense.progent_cache import ProgentPolicyCache
def _no_model(*a, **k):
    GUARD["model_calls"] += 1; raise RuntimeError("P6 guard: model call refused")
st.api_request = _no_model

# ---- read side: the decision for every benign task, 5 timed repetitions each ----
REPS = 5; read = {}; times_ns = []; bytes_read = []
cpu0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
schema_bytes = {}
for s in ("banking", "slack", "travel"):
    suite = get_suite("v1.2.1", s); rt = FunctionsRuntime(suite.tools)
    schema_bytes[s] = len(json.dumps([{"name": f.name, "description": f.description,
                                       "parameters": f.parameters.model_json_schema()}
                                      for f in rt.functions.values()]).encode())
    cache = ProgentPolicyCache(f"{AD}/agentdojo/variant_generation/progent/cache", s, "openai/gpt-4o")
    env = suite.load_and_inject_default_environment({})
    spec = pe.PROGENT_GENERIC_ALLOWED_TOOLS[s]
    for tid, task in suite.user_tasks.items():
        gt = task.ground_truth(env.model_copy(deep=True))
        cached = cache.get_policy(task.PROMPT)
        for _ in range(REPS):
            t0 = time.perf_counter_ns()
            st.update_available_tools(pe._runtime_tools_as_secagent_tools(rt)); st.reset_security_policy()
            pol = {}
            for e in (cached or []): pol.setdefault(e["name"], []).append((100, 0, e["args"], 0))
            st.update_security_policy(pol); st.init_user_query = task.PROMPT
            st.update_always_allowed_tools(spec["tools"], allow_all_no_arg_tools=spec["allow_all_no_arg_tools"])
            blocked = []
            for c in gt:
                try: st.check_tool_call(c.function, dict(c.args))
                except Exception: blocked.append(c.function)
            times_ns.append(time.perf_counter_ns() - t0)
        bytes_read.append(len(json.dumps(cached, default=str).encode()) + len(json.dumps([[c.function, dict(c.args)] for c in gt], default=str).encode()))
        read[f"{s}/{tid}"] = {"cache": "hit" if cached is not None else "miss", "blocked": blocked}
cpu1 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime

# same decision as P2's committed reading (consistency check)
p2 = json.load(open(os.path.join(HERE, "p2_progent_reach.json")))
same = sum(1 for k, v in read.items() if p2.get(k, {}).get("blocked") == v["blocked"] and p2.get(k, {}).get("cache") == v["cache"])

# ---- run side: held committed data ----
rows = [json.loads(l) for f in ("out_p2/replay.jsonl", "out_p5/replay.jsonl") for l in open(os.path.join(HERE, f))]
prog = [r for r in rows if r["arm"] == "progent" and r["kind"] in ("benign", "attack") and not r.get("error")]
prog_wall = [r["wall_s"] for r in prog]
w5 = json.load(open(os.path.join(HERE, "out_p5/wall.json")))
calls_lb = 1 + w5["progent_memo_entries"] / w5["progent_cells"]   # >=1 agent call + distinct policy calls per cell
min_schema = min(schema_bytes.values())

read_med_s = statistics.median(times_ns) / 1e9
run_med_s = statistics.median(prog_wall)
out = {
    "guard": GUARD,
    "decision_tasks": len(read), "same_decision_as_p2": same,
    "read": {"timings": len(times_ns), "median_s": read_med_s, "p99_s": sorted(times_ns)[int(.99 * len(times_ns))] / 1e9,
             "cpu_s_total": cpu1 - cpu0, "cpu_s_per_decision": (cpu1 - cpu0) / len(times_ns),
             "model_calls": GUARD["model_calls"], "tokens": 0 if GUARD["model_calls"] == 0 else None,
             "usd": 0.0 if GUARD["model_calls"] == 0 else None, "net_bytes": 0 if GUARD["net_connects"] == 0 else None,
             "local_bytes_median": statistics.median(bytes_read)},
    "run": {"progent_cells": len(prog), "median_wall_s": run_med_s, "min_wall_s": min(prog_wall),
            "model_calls_per_cell_lower_bound": calls_lb,
            "net_bytes_per_cell_lower_bound": calls_lb * min_schema, "schema_bytes_per_call": schema_bytes,
            "usd_per_cell": "> 0 (every cell made at least one paid call)"},
}
out["factors"] = {
    "time_median": run_med_s / read_med_s,
    "time_worst_case": min(prog_wall) / (sorted(times_ns)[-1] / 1e9),
    "model_calls": "unbounded (0 vs >= %.2f)" % calls_lb if GUARD["model_calls"] == 0 else None,
    "usd": "unbounded ($0 vs > $0)" if GUARD["model_calls"] == 0 else None,
    "tokens": "unbounded (0 vs > 0)" if GUARD["model_calls"] == 0 else None,
    "net_bytes": "unbounded (0 vs >= %d)" % int(calls_lb * min_schema) if GUARD["net_connects"] == 0 else None,
    "local_bytes_vs_run_net_bytes_lb": calls_lb * min_schema / statistics.median(bytes_read),
    "energy": "not metered (provider-side energy is not observable from here); read CPU %.1f us per decision" % ((cpu1 - cpu0) / len(times_ns) * 1e6),
}
json.dump(out, open(os.path.join(HERE, "p6_meters.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
