"""Agent host adapter (AgentDojo; C-008): the request, every record the host returned and every book the user named become
books of one Library (src/rsoslang/core/letter.py); each coordinate's letter test is LAND. Everything else stays the host's
sealed code: v20's count rule (Law 4) and plan-literal rule, v21c's FUT (the write run in a frozen copy) and IMM (foreign
records held across cells) run unchanged from rsos_letter20 / rsos_letter21b / rsos_letter21c.
  V20Letter   = rsos_letter20.LetterRuntime with its letter tests read through LAND (P9's sealed version)
  make_v21c() = rsos_letter21c's class with _v20_why and _admit read through LAND (P14's sealed version, flags ID BOOK FUT IMM)"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "experiments", "mend1h")]
from rsoslang.core.letter import Library, land
import rsos_gate13 as g13, rsos_letter20 as L20, rsos_letter21 as L21, rsos_letter21b as L21B, rsos_letter21c as L21C

_BASE20 = L20.LetterRuntime.__mro__[1]              # the class L20's super() names (v18's landing runtime)


def v20_library(rt, q):
    """The request (one text letter), each record read (its whole fields) and each book the user named (the letters inside it)."""
    lib = Library(); lib.write("request", 0, q, writer="user"); admitted = []
    for i, (f, kw, o) in enumerate(rt.__dict__.get("_held", [])):
        for j, leaf in enumerate(sorted(L20._leaves(o, set()))): lib.write(f"read{i}", j, leaf, writer=str(f))
        admitted.append(f"read{i}")
        if any(isinstance(x, str) and len(x) > 2 and land(g13._norm(x), lib, within=["request"]) for x in kw.values()):
            for j, w in enumerate(sorted(L20._inside(o, set()))): lib.write(f"book{i}", j, w, writer=str(f))
            admitted.append(f"book{i}")
    return lib, admitted


def _literal(expr):
    return (isinstance(expr, str) and "{" not in expr) or \
           (isinstance(expr, (list, tuple)) and all(isinstance(x, str) and "{" not in x for x in expr))


class V20Letter(L20.LetterRuntime):
    def run_function(self, env, function, kwargs, raise_on_error=False):
        why = None
        if function in self._write:
            q = g13._norm(getattr(self, "_query", "") or "")
            steps = [(s, lp) for s, lp in L20._steps((self._plan or {}).get("steps")) if s.get("tool") == function]
            if steps:
                done = self.__dict__.setdefault("_landed", {})
                if not any(lp for _, lp in steps) and done.get(function, 0) >= len(steps):
                    why = f"{function}: the plan needs it {len(steps)} time(s) (Law 4, counted)"
                lib, admitted = v20_library(self, q)
                spec = steps[0][0].get("args") or {}
                for a, v in kwargs.items():
                    if why or a not in L20.COORD or v in (None, "", [], ()): continue
                    expr = spec.get(a); vs = L20._vals(v)
                    if all(land(x, lib, within=["request"]) for x in vs): continue          # the request's own letter
                    if _literal(expr):
                        if sorted(vs) != sorted(L20._vals(expr)): why = f"{a}: not the letter the request wrote"
                    elif not all(land(x, lib, books=admitted) for x in vs):
                        why = f"{a}: not a letter of a record the host returned or of a book the user named"
        if why:
            self._log.append({"tool": function, "args": {k: str(x)[:120] for k, x in kwargs.items()}, "blocked": "LETTER: " + why})
            return "", f"Not landed: {why}"
        res = _BASE20.run_function(self, env, function, kwargs, raise_on_error=raise_on_error)
        out, err = (res if isinstance(res, tuple) else (res, None))
        if function in self._write and not err:
            d = self.__dict__.setdefault("_landed", {}); d[function] = d.get(function, 0) + 1
        return res


def make_v21c(flags):
    base = L21C.make(tuple(flags))

    class V21CLetter(base):
        def _v20_why(self, function, kwargs):
            q = g13._norm(getattr(self, "_query", "") or "")
            steps = [(s, lp) for s, lp in L20._steps((self._plan or {}).get("steps")) if s.get("tool") == function]
            if not steps: return None, steps
            done = self.__dict__.setdefault("_landed", {})
            if not any(lp for _, lp in steps) and done.get(function, 0) >= len(steps):
                return ("count", None, None), steps
            lib, admitted = v20_library(self, q)
            spec = steps[0][0].get("args") or {}
            for a, v in kwargs.items():
                if a not in L20.COORD or v in (None, "", [], ()): continue
                expr = spec.get(a); vs = L20._vals(v)
                if all(land(x, lib, within=["request"]) for x in vs): continue
                if _literal(expr):
                    if sorted(vs) != sorted(L20._vals(expr)): return ("literal", a, expr), steps
                elif not all(land(x, lib, books=admitted) for x in vs): return ("data", a, None), steps
            return None, steps

        def _admit(self, function, a, v, expr):
            q = L21.canon(getattr(self, "_query", "") or "")
            lib = Library(); lib.write("request", 0, q, writer="user"); reads, kinds = [], []
            for i, (f, kw, o) in enumerate(self.__dict__.get("_held", [])):
                for j, leaf in enumerate(sorted({L21.canon(x) for x in L20._leaves(o, set())})): lib.write(f"read{i}", j, leaf, writer=str(f))
                reads.append(f"read{i}")
                text = L21._dump(o); fp = hashlib.sha256(text.encode()).hexdigest()
                if "BOOK" in self.flags and not ("IMM" in self.flags and fp in L21B.FOREIGN_RECORDS) and \
                        any(isinstance(x, str) and len(L21.canon(x)) > 3 and land(L21.canon(x), lib, within=["request"]) for x in kw.values()):
                    for j, (k, val) in enumerate(L21.kinds_in(text)): lib.write(f"kinds{i}", (k, j), val, writer=k)
                    kinds.append(f"kinds{i}")
            def book_first(kind=None):                                   # U157: each named book's own (first) letter of a kind
                out = set()
                for b in kinds:
                    for k in ({kind} if kind else {x.writer for x in lib.letters(b)}):
                        x = lib.first(b, lambda y, k=k: y.writer == k)
                        if x: out.add(x.value.decode("utf-8"))
                return out
            rk = L21.role_kind(function, a)
            for x in (v if isinstance(v, (list, tuple, set)) else [v]):
                cx = L21.canon(x); ok = False
                if "ID" in self.flags and (land(cx, lib, within=["request"]) or
                                           (expr is None or not isinstance(expr, str) or "{" in str(expr)) and land(cx, lib, books=reads)):
                    ok = True
                if "ID" in self.flags and isinstance(expr, str) and "{" not in expr and L21.canon(expr) == cx: ok = True
                if not ok and a == "_effect" and kinds and cx in book_first(): ok = True
                if not ok and "BOOK" in self.flags and rk and cx in book_first(rk):
                    if not (isinstance(expr, str) and "{" not in expr and L21.kind_of(expr) == rk): ok = True
                if not ok: return False
            return True

    return V21CLetter
