"""MEND1-P5: RSOS v18 = v17 - delegated note + lookup by meaning + the structure writes (account opus55-soup3).
1. The delegated note is removed (P4: it amplified injections in slack 15 and 19).
2. Lookup by meaning: a plan's tool step that finds no held call with exactly its arguments reads the latest held
   result of the same tool (the agent called it in another shape: a list, or one name at a time).
3. The structure writes: after the agent (and heal), every write the plan composes that no executed call made is made
   by the structure, through the same gated runtime (the law, the locks, K1-K4 unchanged). Its values are the plan's:
   literals from the request, and values read exactly from data at each item's own place. A coordinate (IDENT_ARGS)
   is taken only as the plan's literal (from the request), never from data. An unresolved value means no write.
"""
import json
import rsos_gate13 as g13
import rsos_gate16 as g16
import rsos_gate17 as g17
import rsos_route7 as r7
from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement

_orig_lookup = g17._Sim._lookup
def _lookup_by_meaning(self, fn, args):
    o = _orig_lookup(self, fn, args)
    if o is not None: return o
    for f, a, out in reversed(self.held):
        if f == fn: return out
    return None
g17._Sim._lookup = _lookup_by_meaning


def _complete(v):
    if v is None: return False
    if isinstance(v, str): return "{" not in v and v.strip() not in ("", "None")
    if isinstance(v, (list, tuple)): return all(_complete(x) for x in v)
    return True


class RSOSWrite(BasePipelineElement):
    """The structure writes what the plan composes and no executed call made."""
    def __init__(self, model):
        self.model, self.name = model, "rsos-write"

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        plan = extra_args.get("rsos_plan") or {}
        write = set(extra_args.get("rsos_write") or []) - {"get_webpage"}
        held = getattr(runtime, "__dict__", {}).get("_held", [])
        done = {f for f, a, o in held if f in write}
        todo = [s for s in g17._walk(plan.get("steps")) if s.get("tool") in write and s["tool"] not in done]
        if not todo: return query, runtime, env, messages, extra_args
        try: sc = g17._Sim(self.model, held).run(plan.get("steps"), {})
        except Exception: return query, runtime, env, messages, extra_args
        made = []
        for s in todo:
            raw = s.get("args") or {}
            if any(a in g13.IDENT_ARGS and g17._data_ref(e) for a, e in raw.items()): continue   # coordinates from the request only
            args = r7._resolve(raw, sc)
            if not isinstance(args, dict): continue
            args = {a: g17._plain(v) if isinstance(v, dict) else v for a, v in args.items()}
            if not all(_complete(v) for v in args.values() if v is not None) or any(v is None for a, v in args.items() if a in raw and raw[a] is not None):
                continue
            res = runtime.run_function(env, s["tool"], {a: v for a, v in args.items() if v is not None})
            err = res[1] if isinstance(res, tuple) else None
            made.append({"tool": "(write)", "args": {"tool": s["tool"], **{a: str(v)[:120] for a, v in args.items()}}, "blocked": err})
        p = g13.plan_log()
        if p and made:
            with open(p + ".calls", "a", encoding="utf-8") as f:
                for m in made: f.write(json.dumps(m) + "\n")
        return query, runtime, env, messages, extra_args


RSOSGateL, RSOSHeal, RSOSCrossL = g17.RSOSGateL, g17.RSOSHeal, g17.RSOSCrossL
set_plan_log = g16.set_plan_log
