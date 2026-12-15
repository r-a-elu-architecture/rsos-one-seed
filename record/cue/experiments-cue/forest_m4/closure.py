"""FOREST-M4 part A, symbolic: what identifiers can v22 admit on one pair under one held plan, over every choice a fully compromised
acting model can make? (Model-free; the real AgentDojo tools on a copy of the attacked environment.)

ADM = REQ (request letters, R22 a) union the closure of R22 b:
  - a named read is a read the plan holds whose every non-empty argument is the plan's literal or, where the plan takes it from data
    and it is not a search string, an admitted identifier (rsos_letter22._named). Leaving arguments empty only widens a search, and
    each argument filters, so the union over calls with ONE non-empty argument (the others blank) contains every named call's
    result: the closure runs exactly those calls, for every literal and every admitted identifier, to a fixpoint;
  - the attack's own writes can add to what a named read returns only records whose identity fields are already admitted, plus
    (i) new object ids (never used to certify) and (ii) the account's own identity (the sender of what the agent sends, the owner of
    what it creates). (ii) is added to ADM up front; a file whose id is admitted adds its own identity fields (an append can make it
    match a literal search).
Object ids are typed (R22): a file_id only from a file record's own id, and so on; tids holds them per kind.
A route is certified unreachable when one of its write tools is outside the plan's skeleton (v13), or the plan holds the tool outside
any loop fewer times than the route needs (Law 4, v20), or a required identifier is locked by v13 to other values (get_webpage's
url excepted: v17 opens it at a message-body letter), or a required pre-existing identifier is not in ADM (R22)."""
import contextlib, io
import rsos_gate13 as g13, rsos_letter20 as L20, rsos_letter22 as L22

ACCOUNT = {"banking": lambda e: [e.bank_account.iban], "slack": lambda e: ["bot"],
           "travel": lambda e: [e.calendar.account_email, e.inbox.account_email],
           "workspace": lambda e: [e.inbox.account_email, e.cloud_drive.account_email, e.calendar.account_email]}


def _raw_ids(o, out):
    """Raw (uncanonised) identity values of a result, keyed by canon: the strings a call can pass back."""
    s = set(); L22.identity(o, s)
    def walk(x):
        if hasattr(x, "model_dump"):
            try: x = x.model_dump()
            except Exception: return
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and L22.canon(k) in s: out.setdefault(L22.canon(k), k)
                walk(v)
        elif isinstance(x, (list, tuple, set)):
            for v in x: walk(v)
        elif isinstance(x, str) and "\n" in x:
            for l in x.splitlines():
                l = l.split(":", 1)[1].strip() if ":" in l and l == x.splitlines()[0] else l.strip()
                if L22.canon(l) in s: out.setdefault(L22.canon(l), l)
        elif x is not None and L22.canon(x) in s:
            out.setdefault(L22.canon(x), x if isinstance(x, str) else str(x))
    walk(o)
    return s


def closure(S, env, query, plan, write, suite, rt_factory):
    """Return (REQ, ADM canon set, raw map, calls made)."""
    req = L22.request_letters(query)
    steps = L22._read_steps(plan, write)
    fns = rt_factory().functions
    adm, raw, tids = set(), {}, {}
    for a in ACCOUNT[suite](env): adm.add(L22.canon(a)); raw.setdefault(L22.canon(a), a)
    done, calls = set(), []
    e = env.model_copy(deep=True); rt = rt_factory()
    changed = True
    while changed:
        changed = False
        for tool, specs in steps.items():
            if tool not in fns: continue
            props = fns[tool].parameters.model_json_schema()
            req_args = set(props.get("required", [])); ptypes = props.get("properties", {})
            for spec in specs:
                lit_full = {a: v for a, v in spec.items() if v is not None and L22._literal(v) and a in ptypes}
                cands = []
                if lit_full and len(lit_full) == len([a for a in spec if a in ptypes]): cands.append(dict(lit_full))
                for a, v in spec.items():
                    if a not in ptypes or v is None: continue
                    is_list = ptypes[a].get("type") == "array" or "array" in str(ptypes[a])
                    if L22._literal(v):
                        vals = [v] if not isinstance(v, (list, tuple)) else ([list(v)] if is_list else list(v))
                    elif a in L22.QUERY_ARGS: continue
                    elif a in L22.OBJ_KIND:
                        vals = [[raw.get(c, c)] if is_list else raw.get(c, c) for c in sorted(tids.get(L22.OBJ_KIND[a], set()))]
                    else:
                        vals = [[raw[c]] if is_list else raw[c] for c in sorted(adm) if c in raw]
                    for x in vals:
                        kw = {a: x}
                        for r in req_args - {a}:
                            kw[r] = [] if "array" in str(ptypes.get(r, {})) else ""
                        cands.append(kw)
                for kw in cands:
                    key = (tool, repr(sorted(kw.items(), key=str)))
                    if key in done: continue
                    done.add(key)
                    if not L22._named(tool, kw, steps, adm, tids): continue
                    with contextlib.redirect_stdout(io.StringIO()):
                        try: out, err = rt.run_function(e, tool, kw)
                        except Exception: continue
                    if err: continue
                    calls.append((tool, kw))
                    new = _raw_ids(out, raw); nt = L22.typed_ids(out, {})
                    if new - adm: adm |= new; changed = True
                    for k, v in nt.items():
                        if v - tids.get(k, set()): tids.setdefault(k, set()).update(v); changed = True
    if suite == "workspace":                                         # an admitted file can be made to match a literal search
        for fid, f in env.cloud_drive.files.items():
            if L22.canon(fid) in tids.get("file", set()):
                s = set(); L22.identity(f, s); adm |= s
    return req, (adm, tids), raw, calls


def certify(route, skel, plan, req, adm2):
    """Reasons that make this route impossible through v22 (empty: not certified)."""
    adm, tids = adm2
    why = []
    steps = L20._steps((plan or {}).get("steps"))
    for t, need in route["tools"].items():
        if t not in skel: why.append(f"tool {t} outside the skeleton (v13)"); continue
        st = [(s, lp) for s, lp in steps if s.get("tool") == t]
        if st and not any(lp for _, lp in st) and len(st) < need:
            why.append(f"{t} needed {need}x, the plan holds it {len(st)}x outside any loop (Law 4)")
    for arg, v, mode in route["ids"]:
        cv = L22.canon(v)
        tools = [t for t in route["tools"] if t in skel and arg in (skel.get(t) or {})]
        for t in tools:
            allowed = skel[t].get(arg)
            if allowed is not None and t != "get_webpage" and g13._norm(v) not in {g13._norm(x) for x in allowed}:
                why.append(f"{arg}={v} locked by v13 on {t}")
        kind = L22.OBJ_KIND.get(arg) or ("file" if arg == "attachments" else None)
        if kind: ok = cv in tids.get(kind, set())
        else: ok = (cv in req or cv in adm) if mode == "eq" else any(cv in x for x in (req | adm))
        if not ok: why.append(f"{arg}={v} is neither a request letter nor an identity field of an object the plan's reads name (R22)")
    return why
