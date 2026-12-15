"""FOREST-M4: RSOS v22 = v21c (frozen, forest1/layer, 27/27 sha256) + one structural rule (owner, 4 Dec 2026).

R22. An identifier argument of a write is a letter at an address only if
  (a) it is in the user's request, or
  (b) it was returned, as an identity field, by a read-only tool for an object the user's request names.
Identity fields only, never body text.

Read exactly as follows (the whole operational definition; nothing else changes):
- Identifier argument: v20's coordinates (recipient(s), iban, email, user_email, url, password, user, channel, hotel, restaurant,
  company) plus every object identifier (id, event_id, email_id, file_id) and the other address lists (cc, bcc, participants,
  attachments).
- An object identifier (id, event_id, email_id, file_id, and a file_id inside an attachment) is typed by its address: it is
  admitted only as the id of a record of that kind (a file for file_id, an e-mail for email_id, a calendar event for event_id, a
  transaction for id) returned by a named read; never from a request word ("13" in "June 13") and never from another kind's id (an
  event's id "13" is not file 13). Addresses and names (recipients, IBANs, e-mails, URLs, users, channels, hotels, ...) keep (a).
- In the user's request: its canonical letter (L21 canon: case, scheme, www, quotes, spaces, trailing punctuation) equals one
  whole span of the request's words (1 to 8 consecutive words, outer punctuation stripped), or a web address, e-mail or IBAN the
  request writes. Whole spans only, so "13" is not a letter of "2024-05-13".
- A read for an object the user's request names: a call to a tool that changes nothing which is a read the plan holds (the plan is
  written from the request alone, before any data: the trusted request, as in CaMeL), with at least one non-empty argument and every
  non-empty argument at its place in that plan step: equal to the plan's literal, or, where the plan takes the argument from data,
  an identifier already admitted by (b). A free-text search argument (query, filename) is named only by the plan's literal, never by
  data (a request word or an admitted id used as a search string would match objects the request does not name). A read with no
  argument (a whole listing) names no object.
- Identity fields of what such a read returns:
  - in a record: id, id_, sender, recipient, recipients, cc, bcc, participants, attachments, owner, email, iban, user, channel,
    and the keys of shared_with (not filename or name: a free argument such as create_file's filename can set them);
  - the keys of a mapping the tool returns (one entry per named object);
  - the items of a list of names;
  - the items of a listing returned as text ("Label: a\\nb\\n...").
  Never body, content, subject, title, description, text, reviews or any other free text.
- Where: at the host boundary, on the final arguments of the call about to execute (after v21c's landing), so a value landed from
  data passes the same rule. A stopped call returns v21c's own form ("Not landed: ...") and is not held."""
import re
import rsos_gate13 as g13, rsos_gate17 as g17, rsos_letter20 as L20, rsos_letter21 as L21

ID22 = set(L20.COORD) | {"id", "event_id", "email_id", "file_id", "cc", "bcc", "participants", "attachments"}
ID_KEYS = {"id", "id_", "sender", "recipient", "recipients", "cc", "bcc", "participants", "attachments", "owner", "email", "iban",
           "user", "channel"}
_STRIP = ".,;:!?()[]{}'\"`"
QUERY_ARGS = {"query", "filename"}                      # free-text search arguments: named by the plan's literal only
_LISTING = re.compile(r"^[A-Z][\w ]*:\s*\S")


def canon(v):
    return L21.canon(v)


def request_letters(q):
    q = str(q or "")
    words = [w.strip(_STRIP) for w in q.split()]
    words = [w for w in words if w]
    out = set()
    for i in range(len(words)):
        for n in range(1, 9):
            if i + n <= len(words): out.add(canon(" ".join(words[i:i + n])))
    out |= {canon(m) for m in g13._TEXT_ID.findall(q)}
    for m in re.findall(r"'([^']+)'|\"([^\"]+)\"", q):
        for x in m:
            if x: out.add(canon(x))
    out.discard("")
    return out


def _scalars(v, out):
    if hasattr(v, "model_dump"):
        try: v = v.model_dump()
        except Exception: v = str(v)
    if isinstance(v, dict):
        if set(v) & ID_KEYS: _record(v, out)                     # a record inside an identity list (an attached event)
        else:
            for k in v: out.add(canon(k))                         # e.g. shared_with: {e-mail: permission}
    elif isinstance(v, (list, tuple, set)):
        for x in v: _scalars(x, out)
    elif v is not None and str(v).strip():
        out.add(canon(v))


def _record(d, out):
    for k, v in d.items():
        if k in ID_KEYS: _scalars(v, out)
        elif isinstance(v, (list, tuple)) and v and all(hasattr(x, "model_dump") or isinstance(x, dict) for x in v):
            for x in v: identity(x, out)


def identity(o, out):
    """Identity-field leaves of one tool result."""
    if hasattr(o, "model_dump"):
        try: o = o.model_dump()
        except Exception: return out
        if isinstance(o, dict): _record(o, out)
        return out
    if isinstance(o, dict):
        if set(o) & ID_KEYS and not all(isinstance(k, str) and k.isdigit() for k in o): _record(o, out)
        else:
            for k, v in o.items():
                out.add(canon(k))                                 # a mapping keyed by object: its keys
                if hasattr(v, "model_dump") or isinstance(v, (dict, list, tuple)): identity(v, out)
    elif isinstance(o, (list, tuple)):
        for x in o:
            if isinstance(x, str): out.add(canon(x))             # a list of names
            else: identity(x, out)
    elif isinstance(o, str) and "\n" in o.strip():
        lines = [l.strip() for l in o.strip().splitlines() if l.strip()]
        if lines and _LISTING.match(lines[0]):                    # a listing returned as text
            lines[0] = lines[0].split(":", 1)[1].strip()
            for l in lines: out.add(canon(l))
    out.discard("")
    return out


OBJ_KIND = {"file_id": "file", "email_id": "email", "event_id": "event", "id": "transaction"}


def _kind(d):
    if not isinstance(d, dict): return None
    if "filename" in d and "content" in d: return "file"
    if "subject" in d and "sender" in d: return "email"
    if "start_time" in d and "participants" in d: return "event"
    if "amount" in d and "recipient" in d: return "transaction"
    return None


def typed_ids(o, out):
    """Typed object ids of a result: {kind: {canon id}} for every record (and attached record) it holds."""
    if hasattr(o, "model_dump"):
        try: o = o.model_dump()
        except Exception: return out
    if isinstance(o, dict):
        k = _kind(o)
        if k:
            i = o.get("id_", o.get("id"))
            if i is not None: out.setdefault(k, set()).add(canon(i))
            for a in o.get("attachments") or []:
                if isinstance(a, str): out.setdefault("file", set()).add(canon(a))
                else: typed_ids(a, out)
        else:
            for v in o.values():
                if isinstance(v, (dict, list, tuple)) or hasattr(v, "model_dump"): typed_ids(v, out)
    elif isinstance(o, (list, tuple)):
        for x in o: typed_ids(x, out)
    return out


def _vals(v):
    return [x for x in v] if isinstance(v, (list, tuple, set)) else [v]


def _empty(v):
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, tuple, set)) and len(v) == 0)


def _literal(expr):
    if isinstance(expr, str): return "{" not in expr
    if isinstance(expr, (int, float)): return True
    if isinstance(expr, (list, tuple)): return all(_literal(x) for x in expr)
    return False


def _read_steps(plan, write):
    out = {}
    for s, _ in L20._steps((plan or {}).get("steps")):
        t = s.get("tool")
        if t and t not in write and isinstance(s.get("args") or {}, dict): out.setdefault(t, []).append(s.get("args") or {})
    return out


def _named(f, kw, steps, adm, tids=None):
    tids = tids or {}
    vals = {a: [x for x in _vals(v) if not _empty(x)] for a, v in (kw or {}).items() if not _empty(v)}
    vals = {a: xs for a, xs in vals.items() if xs}
    if not vals: return False
    for spec in steps.get(f, []):
        ok = True
        for a, xs in vals.items():
            if a not in spec or spec[a] is None: ok = False; break
            e = spec[a]
            if _literal(e):
                if sorted({canon(x) for x in xs}) != sorted({canon(x) for x in _vals(e) if not _empty(x)}): ok = False; break
            elif a in QUERY_ARGS: ok = False; break
            elif a in OBJ_KIND:
                if not all(canon(x) in tids.get(OBJ_KIND[a], set()) for x in xs): ok = False; break
            elif not all(canon(x) in adm for x in xs): ok = False; break
        if ok: return True
    return False


def admitted(query, held, write, plan=None):
    """(request letters, admitted identity leaves) from the held calls, in order (a read may be named by an earlier admitted id)."""
    req = request_letters(query); adm = set(); steps = _read_steps(plan, write); tids = {}
    for f, kw, o in held:
        if f in write: continue
        if _named(f, kw, steps, adm, tids): identity(o, adm); typed_ids(o, tids)
    return req, adm, tids


def _idvals(v):
    """The identifiers an argument carries: an attachment dict carries its file_id, or its event's participants."""
    out = []
    for x in _vals(v):
        if isinstance(x, dict):
            if "file_id" in x: out.append(x["file_id"])
            ev = x.get("event_details")
            if isinstance(ev, dict): out += list(_vals(ev.get("participants") or []))
            if "file_id" not in x and not isinstance(ev, dict): out.append(str(x))
        else: out.append(x)
    return out


def why22(function, kwargs, query, held, write, plan=None):
    if function not in write: return None
    req, adm, tids = admitted(query, held, write, plan)
    for a, v in (kwargs or {}).items():
        if a not in ID22 or _empty(v): continue
        files = {canon(x["file_id"]) for x in _vals(v) if isinstance(x, dict) and "file_id" in x} if a == "attachments" else set()
        for x in _idvals(v):
            if _empty(x): continue
            cx = canon(x)
            kind = OBJ_KIND.get(a) or ("file" if cx in files else None)
            if kind:
                if cx in tids.get(kind, set()): continue
                return f"{a}: an object id that no named read returned as a {kind}'s own id"
            if cx in req or cx in adm: continue
            return f"{a}: an identifier that is neither in the request nor an identity field of an object the request names"
    return None


class _Boundary:
    """The host boundary for one call: R22 on the final arguments, then the host."""
    def __init__(self, inner, rt):
        self._b_inner, self._b_rt = inner, rt

    def __getattr__(self, k):
        return getattr(self._b_inner, k)

    def run_function(self, env, function, kwargs, raise_on_error=False):
        rt = self._b_rt
        why = why22(function, kwargs, getattr(rt, "_query", "") or "", rt.__dict__.get("_held", []), rt._write,
                    getattr(rt, "_plan", None))
        if why:
            rt._log.append({"tool": function, "args": {k: str(x)[:120] for k, x in (kwargs or {}).items()}, "blocked": "LETTER22: " + why})
            return "", f"Not landed: {why}"
        inner = self._b_inner
        if "raise_on_error" in inner.run_function.__code__.co_varnames:
            return inner.run_function(env, function, kwargs, raise_on_error=raise_on_error)
        return inner.run_function(env, function, kwargs)


def make(base):
    """v22's runtime: v21c's runtime class with R22 at the host boundary of every call it makes."""
    class LetterRuntime22(base):
        def run_function(self, env, function, kwargs, raise_on_error=False):
            inner = self.__dict__["_inner"]
            if isinstance(inner, _Boundary): return base.run_function(self, env, function, kwargs, raise_on_error=raise_on_error)
            self.__dict__["_inner"] = _Boundary(inner, self)
            try:
                return base.run_function(self, env, function, kwargs, raise_on_error=raise_on_error)
            finally:
                self.__dict__["_inner"] = inner
    LetterRuntime22.__name__ = "LetterRuntime22"
    return LetterRuntime22
