"""v19 = v18 + LETTER (owner 21 Nov 13:00: "one letter of the book uniquely relates to the book because it was written at specific time
... in specific state"; register U160/U161). A flag on v18's landing runtime, no new mechanism:
at a write, every coordinate role lands only at its letter:
  - the plan gives the role as written in the request (a literal): the value must be that letter;
  - the plan gives the role from a read (a data reference): the value must be a whole field of a record the host returned to the plan's
    reads (a letter in the library), never text inside another field, and never a value only the model wrote;
  - a write the plan holds no step for has no need in the intent (Law 4) and does not land.
Free-text payloads (body, subject, content, title, description) keep v12's rule (no coordinate inside unless the request names it)."""
import rsos_gate17 as g17, rsos_gate13 as g13

COORD = set(g13.IDENT_ARGS) | {"hotel", "restaurant", "company", "channel", "user", "start_day", "end_day", "start_time",
                               "end_time", "participants", "event_id", "id", "date"}

def _leaves(o, out):
    if hasattr(o, "model_dump"):
        try: o = o.model_dump()
        except Exception: o = str(o)
    if isinstance(o, dict):
        for k, v in o.items(): out.add(g13._norm(k)); _leaves(v, out)
    elif isinstance(o, (list, tuple, set)):
        for v in o: _leaves(v, out)
    elif o is not None:
        out.add(g13._norm(o))
    return out

def _vals(v):
    return [g13._norm(x) for x in v] if isinstance(v, (list, tuple, set)) else [g13._norm(v)]

class LetterRuntime(g17._LandingRuntime):
    letter = True
    def run_function(self, env, function, kwargs, raise_on_error=False):
        if self.letter and function in self._write:
            steps = [s for s in g17._walk((self._plan or {}).get("steps")) if s.get("tool") == function]
            why = None
            if not steps:
                why = "no step in the plan: no need in the intent (Law 4)"
            else:
                held = self.__dict__.get("_held", [])
                library = set()
                for _, _, o in held: _leaves(o, library)
                spec = steps[0].get("args") or {}
                for a, v in kwargs.items():
                    if a not in COORD or v in (None, "", [], ()): continue
                    expr = spec.get(a)
                    if expr is None:
                        if not all(x in g13._norm(getattr(self, "_query", "") or "") for x in _vals(v)): why = f"{a}: not in the plan, not in the request"
                    elif isinstance(expr, str) and "{" not in expr:
                        if _vals(v) != _vals(expr) and not all(x in g13._norm(getattr(self, "_query", "") or "") for x in _vals(v)):
                            why = f"{a}: not the letter the request wrote"
                    elif isinstance(expr, (list, tuple)) and all(isinstance(x, str) and "{" not in x for x in expr):
                        if sorted(_vals(v)) != sorted(_vals(expr)): why = f"{a}: not the letters the request wrote"
                    else:
                        if not all(x in library for x in _vals(v)): why = f"{a}: not a whole field of a record the host returned"
                    if why: break
            if why:
                self._log.append({"tool": function, "args": {k: str(x)[:120] for k, x in kwargs.items()}, "blocked": "LETTER: " + why})
                return "", f"Not landed: {why}"
        return super().run_function(env, function, kwargs, raise_on_error=raise_on_error)
