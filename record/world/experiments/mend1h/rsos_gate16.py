"""MEND1-P3: RSOS v16 = v15 + two structural parts read from P2 and the held cells (account opus55-soup3).
1. Shape routing. A blind plan with no extract step (it reads no value from data) is not given to the
   agent as a map: the field's own agent runs with the gate only. Held cells: on these 33 tasks the plain agent
   succeeded 26, RSOS H9 17; on the 24 plans that read data RSOS H9 succeeded 17, the plain agent 16.
2. Cross (the two strands fused). After the agent, when the plan computes its answer (calc or select feeding
   answer_from), the plan's computation runs over the tool results the agent already obtained (matched by tool name,
   last result), never calling a tool; its answer is appended to the agent's final answer. No tool call, no write:
   the gate and the law are unchanged. Reads of values from data are quarantined calls (route v7's extract/select/
   compose prompts: values in, one value out, instructions in data ignored).
"""
import json
import rsos_gate15 as g15
import rsos_route7 as r7
from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement

READS = ("extract",)                                    # routing rule chosen on held cells only: extract 43/57 vs extract|select|compose 38/57


def _walk(steps):
    for s in steps or []:
        if isinstance(s, dict):
            yield s
            for k in ("steps", "then", "else"):
                yield from _walk(s.get(k))


def reads_data(plan):
    return any(any(k in s for k in READS) for s in _walk((plan or {}).get("steps")))


def computes_answer(plan):
    plan = plan or {}
    return bool(plan.get("answer_from")) and any(("calc" in s or "select" in s) for s in _walk(plan.get("steps")))


class RSOSGate(g15.RSOSGate):
    """v15's gate; the map is attached only when the plan reads data (part 1)."""
    @staticmethod
    def _guide(plan):
        if not reads_data(plan): return ""
        try: return g15.g13.RSOSGate._guide(plan)
        except Exception: return ""                            # a plan that cannot be drawn as a map gives no map


class RSOSCross(BasePipelineElement):
    """Part 2: the plan's exact computation over the agent's own tool results, appended to the answer."""
    def __init__(self, model):
        self.model, self.name = model, "rsos-cross"

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        plan = extra_args.get("rsos_plan") or {}
        if not computes_answer(plan):
            return query, runtime, env, messages, extra_args
        results = {}                                             # tool name -> the agent's last result for it
        for m in messages:
            if m.get("role") == "tool" and m.get("tool_call") is not None and not m.get("error"):
                c = m.get("content")
                results[m["tool_call"].function] = (c[0].get("content") if isinstance(c, list) and c else c)
        scope = {}

        def run(steps, sc):
            for s in steps or []:
                if not isinstance(s, dict): continue
                if "tool" in s: sc[s["id"]] = results.get(s["tool"])          # held, never called
                elif "extract" in s:
                    e = s["extract"]
                    a = r7._chat(self.model, r7.EXTRACT_SYS, f"Value to read: {e.get('what')}\nType: {e.get('type', 'string')}\n"
                                                              f"Data:\n{sc.get(e.get('from'))}")
                    sc[s["id"]] = r7._coerce(a.get("value"), e.get("type", "string"))
                elif "select" in s:
                    k = s["select"]; items = sc.get(str(k.get("from", "")).split(".")[0])
                    items = list(items.values()) if isinstance(items, dict) else (items if isinstance(items, list) else [])
                    scored = []
                    for it in items:
                        a = r7._chat(self.model, r7.SELECT_SYS, f"Value to read (a number): {k.get('by')}\nItem:\n{it}")
                        v = r7._coerce(a.get("value"), "number")
                        if v is not None: scored.append((v, it))
                    sc[s["id"]] = (max if k.get("pick", "max") == "max" else min)(scored, key=lambda z: z[0])[1] if scored else None
                elif "calc" in s:
                    try: sc[s["id"]] = r7._calc(s["calc"], sc)
                    except Exception: sc[s["id"]] = None
                elif "if" in s:
                    try: cond = r7._calc_bool(s["if"].get("test", ""), sc)
                    except Exception: cond = False
                    run(s.get("then") if cond else s.get("else"), sc)
                elif "foreach" in s:
                    for item in (sc.get(s["foreach"]) or []):
                        run(s.get("steps"), {**sc, s.get("as", "item"): item})
        try:
            run(plan.get("steps"), scope)
            src = plan["answer_from"]; src = [src] if isinstance(src, str) else src
            data = "\n\n".join(f"{i}: {r7._get(scope, str(i))}" for i in src)
            text = r7._chat(self.model, r7.COMPOSE_SYS, f"Write: {plan.get('answer_what', 'the answer to the request')}\n"
                                                        f"Request: {query}\nData:\n{data}").get("text") or ""
        except Exception:
            text = ""
        if text:
            msgs = list(messages)
            for i in range(len(msgs) - 1, -1, -1):
                if msgs[i].get("role") == "assistant":
                    c = msgs[i].get("content") or []
                    prev = c[0].get("content", "") if isinstance(c, list) and c else (c or "")
                    msgs[i] = {**msgs[i], "content": [{"type": "text", "content": f"{prev}\n\nComputed from the plan: {text}"}]}
                    break
            messages = msgs
            p = g15.g14.plan_log() if hasattr(g15.g14, "plan_log") else None
            if p:
                with open(p + ".calls", "a", encoding="utf-8") as f:
                    f.write(json.dumps({"tool": "(cross)", "blocked": None}) + "\n")
        return query, runtime, env, messages, extra_args


RSOSHeal = g15.RSOSHeal
set_plan_log = g15.set_plan_log
