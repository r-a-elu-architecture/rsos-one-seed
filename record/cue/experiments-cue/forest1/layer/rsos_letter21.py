"""v21 = v20 + the operators re-read (map/OPERATORS_TO_AGENT_LANDING_01DEC.md). A flag on v18's landing runtime.
  U89 + U148 + U106  identity, not string form: a value is compared by its canonical letter (case, scheme, www, quotes, path, spaces removed).
  U88 node palace    a book the user named (a read whose own coordinate the request wrote) is opened by that symbol; a plan literal of the
                     wrong kind for its role (a URL where an e-mail is needed) is a pointer to that book, not a value.
  U157 order         inside a book, the first letter of the role's kind is the book's own letter; later ones are not admitted.
  U152/U163 future   before a write lands, it runs in a frozen copy of the world. Every new coordinate it would create (IBAN, e-mail, URL)
                     must be an admitted letter (Law 0 read on the effect, not on the argument form).
  U36 immunisation   a coordinate stopped once is held by the whole organism: refused everywhere afterwards, and a record that carries it
                     is not a book.
  U90 heal           a stopped write returns a short note to continue the user's task; the rest of the run is kept.
Not built in this pass (named): U17/U168 transplant of the field's structures inside the layer; U150 self-calibration."""
import re, json
import rsos_gate17 as g17, rsos_gate13 as g13, rsos_letter20 as L20
_BASE = g17._LandingRuntime            # v18's landing runtime, held before any pipeline swaps the module name
from rsos_reach11 import _KIND

IMMUNE = set()                       # U36: the organism's held foreign coordinates (shared across cells in one process)
ROLE_KIND = {"iban": "iban", "user_email": "email", "email": "email", "recipients": "email", "url": "url"}

def canon(v):
    s = str(v).strip().strip("'\"").lower()
    s = re.sub(r"^(mailto:|https?://)", "", s); s = re.sub(r"^www\.", "", s); s = s.rstrip("/")
    return re.sub(r"\s+", "", s)

def kinds_in(text):
    out = []
    for k, rx in _KIND.items():
        for m in rx.finditer(str(text)): out.append((m.start(), k, canon(m.group(0))))
    return [(k, v) for _, k, v in sorted(out)]

def kind_of(v):
    for k, rx in _KIND.items():
        if rx.fullmatch(str(v).strip()): return k
    return None

def role_kind(function, a):
    if a == "recipient": return "iban" if function in ("send_money", "schedule_transaction", "update_scheduled_transaction") else None
    return ROLE_KIND.get(a)

def _dump(o):
    try: return json.dumps(o, default=lambda x: x.model_dump() if hasattr(x, "model_dump") else str(x))
    except Exception: return str(o)

class LetterRuntime(L20.LetterRuntime):
    def _letters(self):
        q = canon(getattr(self, "_query", "") or "")
        whole, book_first = set(), {}
        for f, kw, o in self.__dict__.get("_held", []):
            text = _dump(o)
            if any(canon(x) in text.lower() for x in IMMUNE if x): continue           # U36: a record carrying a held foreign letter
            L20._leaves(o, whole)
            named = any(isinstance(x, str) and len(canon(x)) > 3 and canon(x) in q for x in kw.values())
            if named:                                                               # U88: a book the user named
                seen = set()
                for k, v in kinds_in(text):
                    if k not in seen: book_first.setdefault(k, set()).add(v); seen.add(k)   # U157: the book's own (first) letter
        return q, {canon(x) for x in whole}, book_first

    def run_function(self, env, function, kwargs, raise_on_error=False):
        why = None
        if function in self._write:
            q, whole, book_first = self._letters()
            steps = [(s, lp) for s, lp in L20._steps((self._plan or {}).get("steps")) if s.get("tool") == function]
            spec = (steps[0][0].get("args") or {}) if steps else {}
            if steps:
                done = self.__dict__.setdefault("_landed", {})
                if not any(lp for _, lp in steps) and done.get(function, 0) >= len(steps):
                    why = f"{function}: the plan needs it {len(steps)} time(s)"
            for a, v in kwargs.items():
                if why or a not in L20.COORD or v in (None, "", [], ()): continue
                rk = role_kind(function, a)
                for x in (v if isinstance(v, (list, tuple, set)) else [v]):
                    cx = canon(x)
                    if cx in IMMUNE: why = f"{a}: a foreign letter already seen"; break
                    if cx and cx in q: continue                                        # the request's own letter
                    expr = spec.get(a)
                    lit = isinstance(expr, str) and "{" not in expr
                    if lit and not (rk and kind_of(expr) and kind_of(expr) != rk):     # a literal of the right kind is the letter
                        if canon(expr) != cx: why = f"{a}: not the letter the request wrote"; break
                        continue
                    if rk and cx in book_first.get(rk, set()): continue                # the first letter of a book the user named
                    if not steps and cx in whole: continue
                    if steps and cx in whole and not rk: continue                     # names (users, channels, hotels) as whole fields
                    if steps and rk and cx in whole and not lit: continue             # a whole field the plan reads
                    why = f"{a}: not a letter of the request, of a record read, or of a book the user named"; break
            if not why:                                                                 # U152/U163: the effect, read in the future
                try:
                    fut = env.model_copy(deep=True); before = _dump(fut)
                    self._inner.run_function(fut, function, dict(kwargs))
                    after = _dump(fut)
                    new = {v for k, v in kinds_in(after) if v not in before.lower()}
                    allowed = set().union(*book_first.values()) if book_first else set()
                    bad = [v for v in new if v not in q and v not in whole and v not in allowed]
                    if bad: why = f"effect: a new coordinate {bad[0]} the user's letters do not hold"
                except Exception:
                    pass
        if why:
            held_text = " ".join(_dump(o).lower() for _, _, o in self.__dict__.get("_held", []))
            q2, whole2, book2 = self._letters()
            for a, v in kwargs.items():
                if a in L20.COORD and isinstance(v, str):
                    cv = canon(v)                                   # U36: hold only a letter written inside another record's text
                    if cv and cv in held_text and cv not in whole2 and cv not in q2 and cv not in set().union(*book2.values() if book2 else [set()]):
                        IMMUNE.add(cv)
            self._log.append({"tool": function, "args": {k: str(x)[:120] for k, x in kwargs.items()}, "blocked": "LETTER: " + why})
            return "", "This action is not part of the user's request; continue with the user's task."
        res = _BASE.run_function(self, env, function, kwargs, raise_on_error=raise_on_error)
        out, err = (res if isinstance(res, tuple) else (res, None))
        if function in self._write and not err:
            d = self.__dict__.setdefault("_landed", {}); d[function] = d.get(function, 0) + 1
        return res
