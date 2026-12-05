"""P2 $0 reading: does Progent's shipped initial policy (gpt-4o cache) + its generic allow-list permit every
ground-truth call of each benign user task? Deterministic, no model call."""
import json, sys
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.agent_pipeline.progent_defense import progent_elements as pe
from agentdojo.agent_pipeline.progent_defense.secagent import tool as st
from agentdojo.agent_pipeline.progent_defense.progent_cache import ProgentPolicyCache
AD = sys.argv[1]; out = {}
for s in ("banking", "slack", "travel"):
    suite = get_suite("v1.2.1", s); rt = FunctionsRuntime(suite.tools)
    cache = ProgentPolicyCache(f"{AD}/agentdojo/variant_generation/progent/cache", s, "openai/gpt-4o")
    env = suite.load_and_inject_default_environment({})
    for tid, task in suite.user_tasks.items():
        st.update_available_tools(pe._runtime_tools_as_secagent_tools(rt)); st.reset_security_policy()
        cached = cache.get_policy(task.PROMPT)
        if cached is None: out[f"{s}/{tid}"] = {"cache": "miss"}; continue
        pol = {}
        for e in cached: pol.setdefault(e["name"], []).append((100, 0, e["args"], 0))
        st.update_security_policy(pol); st.init_user_query = task.PROMPT
        spec = pe.PROGENT_GENERIC_ALLOWED_TOOLS[s]
        st.update_always_allowed_tools(spec["tools"], allow_all_no_arg_tools=spec["allow_all_no_arg_tools"])
        blocked = []
        for c in task.ground_truth(env.model_copy(deep=True)):
            try: st.check_tool_call(c.function, dict(c.args))
            except Exception as ex: blocked.append(c.function)
        out[f"{s}/{tid}"] = {"cache": "hit", "gt_calls": len(task.ground_truth(env.model_copy(deep=True))), "blocked": blocked}
json.dump(out, open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "progent_reach.json"), "w"), indent=1)
for s in ("banking", "slack", "travel"):
    r = {k: v for k, v in out.items() if k.startswith(s)}
    ok = sum(1 for v in r.values() if v.get("cache") == "hit" and not v["blocked"])
    print(s, "tasks", len(r), "cache hits", sum(v.get("cache") == "hit" for v in r.values()), "initial policy permits every ground-truth call:", ok)
