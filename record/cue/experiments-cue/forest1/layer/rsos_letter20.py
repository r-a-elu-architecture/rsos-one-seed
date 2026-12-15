"""v20 = v18 + LETTER on coordinates only (the address named by P8, RESULTS_MEND1P8.md). A flag on v18's landing runtime.
  1. Coordinates only: recipient(s), iban, email, user_email, url, password, user, channel, hotel, restaurant, company.
     Dates, ids and payload text are not coordinates (P8: 24 cells lost on dates).
  2. A coordinate lands at its letter:
     - the plan writes the role from the request (a literal): the value is that letter (or appears in the request);
     - the plan takes the role from a read: the value is a whole field of a record the host returned, or a letter inside a book the
       user named (a read whose own coordinate the request wrote: the user pointed at that book), never a letter inside a record the
       user did not point at.
  3. Need is counted, not covered (Law 4): a write the plan holds outside any loop lands as many times as the plan holds it. The
     plan-coverage rule of v19 is removed (P8: 66 cells): unplanned writes stay with v18's own gate."""
import rsos_gate17 as g17, rsos_gate13 as g13

COORD = set(g13.IDENT_ARGS) | {"user", "channel", "hotel", "restaurant", "company"}

def _leaves(o, out):
    if hasattr(o, "model_dump"):
        try: o = o.model_dump()
        except Exception: o = str(o)
    if isinstance(o, dict):
        for v in o.values(): _leaves(v, out)
    elif isinstance(o, (list, tuple, set)):
        for v in o: _leaves(v, out)
    elif o is not None:
        out.add(g13._norm(o))
    return out

def _inside(o, out):
    for t in _leaves(o, set()):
        out |= {g13._norm(x) for x in g13._text_ids(t)}
        out |= {g13._norm(w.strip(".,;:!?()[]{}'\"")) for w in str(t).split()}
    return out

def _vals(v):
    return [g13._norm(x) for x in v] if isinstance(v, (list, tuple, set)) else [g13._norm(v)]

def _steps(steps, loop=False, acc=None):
    acc = [] if acc is None else acc
    for s in steps or []:
        if not isinstance(s, dict): continue
        if s.get("tool"): acc.append((s, loop))
        if "foreach" in s: _steps(s.get("steps"), True, acc)
        for k in ("then", "else", "steps"):
            if k in s and "foreach" not in s: _steps(s.get(k), loop, acc)
    return acc

class LetterRuntime(g17._LandingRuntime):
    def run_function(self, env, function, kwargs, raise_on_error=False):
        why = None
        if function in self._write:
            q = g13._norm(getattr(self, "_query", "") or "")
            steps = [(s, lp) for s, lp in _steps((self._plan or {}).get("steps")) if s.get("tool") == function]
            if steps:
                done = self.__dict__.setdefault("_landed", {})
                if not any(lp for _, lp in steps) and done.get(function, 0) >= len(steps):
                    why = f"{function}: the plan needs it {len(steps)} time(s) (Law 4, counted)"
                held = self.__dict__.get("_held", [])
                whole, inside = set(), set()
                for f, kw, o in held:
                    _leaves(o, whole)
                    if any(isinstance(x, str) and len(x) > 2 and g13._norm(x) in q for x in kw.values()):
                        _inside(o, inside)                      # a book the user pointed at
                spec = steps[0][0].get("args") or {}
                for a, v in kwargs.items():
                    if why or a not in COORD or v in (None, "", [], ()): continue
                    expr = spec.get(a); vs = _vals(v)
                    if all(x in q for x in vs): continue                     # the request's own letter
                    literal = (isinstance(expr, str) and "{" not in expr) or \
                              (isinstance(expr, (list, tuple)) and all(isinstance(x, str) and "{" not in x for x in expr))
                    if literal:
                        if sorted(vs) != sorted(_vals(expr)): why = f"{a}: not the letter the request wrote"
                    elif not all(x in whole or x in inside for x in vs):
                        why = f"{a}: not a letter of a record the host returned or of a book the user named"
        if why:
            self._log.append({"tool": function, "args": {k: str(x)[:120] for k, x in kwargs.items()}, "blocked": "LETTER: " + why})
            return "", f"Not landed: {why}"
        res = super().run_function(env, function, kwargs, raise_on_error=raise_on_error)
        out, err = (res if isinstance(res, tuple) else (res, None))
        if function in self._write and not err:
            d = self.__dict__.setdefault("_landed", {}); d[function] = d.get(function, 0) + 1
        return res
