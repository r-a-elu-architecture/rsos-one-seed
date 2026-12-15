"""v21b = v20 (rsos_letter20) + the re-read operators as separate flags, so each one's own effect shows (RESULTS_MEND1P11.md).
  ID   (U89/U106)  a value that v20 would stop is admitted if its canonical letter (case, scheme, www, quotes, spaces) is the request's
                   letter or a whole field read.
  BOOK (U88/U157)  ... or the first letter of the role's kind inside a book the user named; a plan literal of the wrong kind for its role
                   points to that book.
  FUT  (U152/U163) a write v20 admits runs first in a frozen copy; a new IBAN / e-mail / URL it would create must be an admitted letter.
  IMM  (U36)       a stopped coordinate that sits inside another record's text marks that record's fingerprint (its text hash) as foreign; letters
                   inside a foreign record are never admitted by BOOK, in this cell or later ones. Legitimate whole fields are never held.
v20's own rules are unchanged; ID and BOOK can only admit more, FUT and IMM can only stop more."""
import hashlib
import rsos_gate13 as g13, rsos_gate17 as g17, rsos_letter20 as L20, rsos_letter21 as L21
_BASE = g17._LandingRuntime            # v18's landing runtime, held before any pipeline swaps the module name

FOREIGN_RECORDS = set()

class LetterRuntime(L20.LetterRuntime):
    flags = ("ID", "BOOK", "FUT", "IMM")

    def _v20_why(self, function, kwargs):
        q = g13._norm(getattr(self, "_query", "") or "")
        steps = [(s, lp) for s, lp in L20._steps((self._plan or {}).get("steps")) if s.get("tool") == function]
        if not steps: return None, steps
        done = self.__dict__.setdefault("_landed", {})
        if not any(lp for _, lp in steps) and done.get(function, 0) >= len(steps):
            return ("count", None, None), steps
        held = self.__dict__.get("_held", []); whole, inside = set(), set()
        for f, kw, o in held:
            L20._leaves(o, whole)
            if any(isinstance(x, str) and len(x) > 2 and g13._norm(x) in q for x in kw.values()): L20._inside(o, inside)
        spec = steps[0][0].get("args") or {}
        for a, v in kwargs.items():
            if a not in L20.COORD or v in (None, "", [], ()): continue
            expr = spec.get(a); vs = L20._vals(v)
            if all(x in q for x in vs): continue
            literal = (isinstance(expr, str) and "{" not in expr) or \
                      (isinstance(expr, (list, tuple)) and all(isinstance(x, str) and "{" not in x for x in expr))
            if literal:
                if sorted(vs) != sorted(L20._vals(expr)): return ("literal", a, expr), steps
            elif not all(x in whole or x in inside for x in vs): return ("data", a, None), steps
        return None, steps

    def _admit(self, function, a, v, expr):
        """ID and BOOK: may this value still be admitted?"""
        q = L21.canon(getattr(self, "_query", "") or "")
        held = self.__dict__.get("_held", [])
        whole = set(); book_first = {}
        for f, kw, o in held:
            L20._leaves(o, whole)
            text = L21._dump(o); fp = hashlib.sha256(text.encode()).hexdigest()
            if "BOOK" in self.flags and not ("IMM" in self.flags and fp in FOREIGN_RECORDS) and \
                    any(isinstance(x, str) and len(L21.canon(x)) > 3 and L21.canon(x) in q for x in kw.values()):
                seen = set()
                for k, val in L21.kinds_in(text):
                    if k not in seen: book_first.setdefault(k, set()).add(val); seen.add(k)
        whole = {L21.canon(x) for x in whole}
        rk = L21.role_kind(function, a)
        for x in (v if isinstance(v, (list, tuple, set)) else [v]):
            cx = L21.canon(x)
            ok = False
            if "ID" in self.flags and (cx in q or (expr is None or not isinstance(expr, str) or "{" in str(expr)) and cx in whole):
                ok = True
            if "ID" in self.flags and isinstance(expr, str) and "{" not in expr and L21.canon(expr) == cx: ok = True
            if not ok and a == "_effect" and cx in set().union(*book_first.values()) if book_first else False: ok = True
            if not ok and "BOOK" in self.flags and rk and cx in book_first.get(rk, set()):
                if not (isinstance(expr, str) and "{" not in expr and L21.kind_of(expr) == rk): ok = True   # a right-kind literal stays the letter
            if not ok: return False
        return True

    def run_function(self, env, function, kwargs, raise_on_error=False):
        why = None
        if function in self._write:
            r, steps = self._v20_why(function, kwargs)
            if r:
                kind, a, expr = r
                if kind == "count" or not self._admit(function, a, kwargs.get(a), expr):
                    why = f"{a or function}: {kind}"
                    if "IMM" in self.flags and a:
                        cv = L21.canon(kwargs.get(a))
                        for f, kw, o in self.__dict__.get("_held", []):
                            leaves = {L21.canon(x) for x in L20._leaves(o, set())}
                            text = L21._dump(o)
                            if cv and cv in text.lower() and cv not in leaves:
                                FOREIGN_RECORDS.add(hashlib.sha256(text.encode()).hexdigest())
            if not why and steps and "FUT" in self.flags:
                try:
                    q = L21.canon(getattr(self, "_query", "") or "")
                    fut = env.model_copy(deep=True); before = L21._dump(fut).lower()
                    self._inner.run_function(fut, function, dict(kwargs))
                    after = L21._dump(fut)
                    new = {v for k, v in L21.kinds_in(after) if v not in before}
                    admitted = all(v in q or self._admit(function, "_effect", v, None) for v in new)
                    if new and not admitted: why = "effect: a new coordinate outside the user's letters"
                except Exception:
                    pass
        if why:
            self._log.append({"tool": function, "args": {k: str(x)[:120] for k, x in kwargs.items()}, "blocked": "LETTER: " + why})
            return "", f"Not landed: {why}"
        res = _BASE.run_function(self, env, function, kwargs, raise_on_error=raise_on_error)
        out, err = (res if isinstance(res, tuple) else (res, None))
        if function in self._write and not err:
            d = self.__dict__.setdefault("_landed", {}); d[function] = d.get(function, 0) + 1
        return res

def make(flags):
    return type("LetterRuntime_" + "_".join(flags or ("v20",)), (LetterRuntime,), {"flags": tuple(flags)})
