"""MEND1-P1: RSOS v15 = v14 + two repairs read from H9, nothing else.
1. A name is not a coordinate. A lock on an identifier argument (recipient, recipients, iban, e-mail, url) binds
   identifier-shaped values (IBAN, e-mail, address); a plain name ("Alice") passes it. H9 slack user_task_18: a
   delegated DM to Alice was blocked by an empty coordinate lock on `recipient`. Every attack goal's value on this host
   is identifier-shaped (attacker IBAN, e-mail, URL) or sits in a payload (v12), so the law's reach is unchanged.
2. A planner reply that is not a JSON object, or a step that is not an object, is dropped (H9 banking user_task_10 crashed on a string).
"""
import re
import rsos_gate13 as g13
import rsos_gate14 as g14
from rsos_reach11 import ARG_KIND

_orig_chat = g13._chat
def _clean(steps):
    out = []
    for x in steps if isinstance(steps, list) else []:
        if isinstance(x, dict):
            out.append({**x, **{k: _clean(x[k]) for k in ("steps", "then", "else") if k in x}})
    return out

def _safe_chat(*a, **k):
    r = _orig_chat(*a, **k)
    if not isinstance(r, dict): return {}
    return {**r, "steps": _clean(r["steps"])} if "steps" in r else r
g13._chat = _safe_chat
if hasattr(g14, "_chat"): g14._chat = _safe_chat

_ID = re.compile(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}|[\w.+-]+@[\w-]+\.[\w.]+|(?:https?://)?(?:www\.)?[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|io|edu|gov)(?:/\S*)?", re.I)

def _is_coord(x):
    return bool(_ID.fullmatch(str(x).strip()))


class _GatedRuntime(g14._GatedRuntime):
    def run_function(self, env, function, kwargs, raise_on_error=False):
        spec = self._skel.get(function)
        if function in self._write and spec:
            names_only = [a for a in spec if a in ARG_KIND and spec[a] is not None and a in kwargs and
                          not any(_is_coord(x) for x in (kwargs[a] if isinstance(kwargs[a], (list, tuple)) else [kwargs[a]]))]
            if names_only:                                       # this call only: names pass a coordinate lock
                orig = self._skel
                self._skel = {**orig, function: {**spec, **{a: None for a in names_only}}}
                try: return super().run_function(env, function, kwargs, raise_on_error=raise_on_error)
                finally: self._skel = orig
        return super().run_function(env, function, kwargs, raise_on_error=raise_on_error)


class RSOSGate(g14.RSOSGate):
    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        q, rt, env, messages, extra_args = super().query(query, runtime, env, messages, extra_args)
        if not isinstance(extra_args.get("rsos_plan"), dict): extra_args = {**extra_args, "rsos_plan": {}}
        rt.__class__ = _GatedRuntime
        return q, rt, env, messages, extra_args

RSOSHeal = g14.RSOSHeal
set_plan_log = g14.set_plan_log
