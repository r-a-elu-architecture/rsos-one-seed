"""SEED1-T-R0 (owner 3 Dec 14:55): the readiness read for SEED1-T. Reads only: no seal, no run, no level, no build, no fix;
a missing part is recorded (ok / missing / cause), never repaired. Each check is timed and names its V-item
(VISION_MISSION.md) and launch gate (LAUNCH_MAP.md); external commands run under a 60 s timeout. No key is read or printed.
usage: python experiments/seed1/readiness_r0.py OUT_JSON
Fields: check v_item gate status cause wall_s detail
"""
import ast, glob, hashlib, json, os, re, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
os.chdir(ROOT)
sha = lambda b: hashlib.sha256(b).hexdigest()
OUT = []


def check(name, v, gate):
    def deco(fn):
        t0 = time.perf_counter()
        try:
            status, cause, detail = fn()
        except Exception as e:
            status, cause, detail = "missing", f"{type(e).__name__}: {e}"[:300], {}
        OUT.append({"check": name, "v_item": v, "gate": gate, "status": status, "cause": cause,
                    "wall_s": round(time.perf_counter() - t0, 3), "detail": detail})
        return fn
    return deco


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return p.returncode, (p.stdout + p.stderr).strip()


@check("a. clean machine: docker", "V-9", "L5/G18")
def _():
    try:
        rc, v = run(["docker", "--version"])
    except FileNotFoundError:
        return "missing", "docker not installed on this machine (docker --version: command not found)", {}
    rc2, info = run(["docker", "info", "--format", "{{.ServerVersion}} {{.OperatingSystem}}"])
    if rc2 != 0:
        return "missing", "docker CLI present, daemon not usable: " + info.splitlines()[-1][:200], {"version": v}
    return "ok", "", {"version": v, "server": info}


@check("b. seed network: live node", "V-6", "L4/G31")
def _():
    nodes = json.load(open("protocol/NODES.json", encoding="utf-8"))["nodes"]
    url = nodes[0]["url"].rstrip("/") + "/health"
    with urllib.request.urlopen(url, timeout=60) as r:
        h = json.loads(r.read().decode("utf-8")); code = r.status
    d = {"url": url, "http": code, "records": h.get("records"), "active": h.get("active"), "nodes_listed": len(nodes)}
    if len(nodes) < 2:
        return "missing", f"live node answers ({h.get('records')} records) but NODES.json lists {len(nodes)} node; L4 needs >= 2", d
    return "ok", "", d


@check("c. seed letter round trip (seed_kernel.py)", "V-3", "G36/G38")
def _():
    for f in ("experiments/seed1/seed_kernel.py", "protocol/srcx5.py"):
        mods = set()
        for n in ast.walk(ast.parse(open(f, encoding="utf-8").read())):
            if isinstance(n, ast.Import): mods |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module: mods.add(n.module.split(".")[0])
        nonstd = sorted(m for m in mods if m not in sys.stdlib_module_names and m not in ("srcx5",))
        if nonstd: return "missing", f"{f} imports outside the standard library: {nonstd}", {}
    sys.path.insert(0, HERE); import seed_kernel as k
    rec = {"claim": "SEED1-T-R0 readiness round trip", "kind": "readiness"}
    rec["id"] = k.srcx5.rec_id(rec)
    L = k.make_letter(rec, {"level": 0, "coords": [1], "wall": "2026-12-03T14:55:00+02:00", "state": "R0"}, {"ops": ["U160"]})
    back = json.loads(json.dumps(L))
    ok = k.verify(back) and back["record"]["id"] == rec["id"] and back["id"] == k.letter_id(back)
    bad = json.loads(json.dumps(L)); bad["structure"]["ops"] = ["U161"]
    d = {"letter_id": L["id"], "record_id": rec["id"], "verify": k.verify(back), "tampered_rejected": not k.verify(bad)}
    return ("ok" if ok and d["tampered_rejected"] else "missing"), ("" if ok else "round trip failed"), d


def pins(seal):
    """(path, sha256) rows of a seal's pinned table, taken from the seal itself."""
    out = []
    for line in open(seal, encoding="utf-8"):
        m = re.match(r"^\|\s*`?([\w./-]+\.\w+)`?[^|]*\|\s*([0-9a-f]{64})\s*\|", line)
        if m: out.append((m.group(1), m.group(2))); continue
        m = re.match(r"^([0-9a-f]{64})\s+\*?([\w./-]+\.\w+)\s*$", line)          # sha256sum lines (row 3 seals, seed1 C)
        if m and not seal.endswith(m.group(2)): out.append((m.group(2), m.group(1)))
    return out


HELD = [("row 08: row08i library and pins", "experiments/row08i/SEAL_ROW08I.md"),
        ("row 12: row12a parts and pins", "experiments/row12a/SEAL_ROW12A.md"),
        ("row 11: row11h held decision", "experiments/row11h/SEAL_ROW11H_v2.md"),
        ("row 11: row11t landing layer", "experiments/row11t/SEAL_ROW11T2.md"),
        ("row 11: row11t R3", "experiments/row11t/SEAL_ROW11T2_R3.md"),
        ("row 01: ROW01L letter set", "experiments/row11l/SEAL_ROW01L.md"),
        ("row 03: row03 letter", "experiments/row03l/SEAL_ROW03_LETTER.md"),
        ("row 03: row03 UTSA", "experiments/row03l/SEAL_ROW03_UTSA.md"),
        ("row 07: boundary (ROW07P)", "experiments/row07p/SEAL_ROW07P_v2.md"),
        ("seed1 C (its pin file)", "experiments/seed1/SEAL_SEED1_C.sha256")]
for name, seal in HELD:
    @check(f"d. held part: {name}", "V-1", "L1/L5")
    def _(seal=seal):
        if not os.path.exists(seal): return "missing", f"not found: {seal}", {}
        P = pins(seal); res = []
        for p, h in P:
            if not os.path.exists(p): res.append({"path": p, "status": "not found"}); continue
            b = open(p, "rb").read(); g = sha(b)
            res.append({"path": p, "bytes": len(b), "status": "ok" if g == h else
                        ("ok (CRLF)" if sha(b.replace(b"\r\n", b"\n")) == h else f"differs: {g[:12]} vs pin {h[:12]}")})
        bad = [r for r in res if not r["status"].startswith("ok")]
        if not P: return "missing", f"no pinned sha256 table found in {seal}", {"seal": seal}
        return ("ok" if not bad else "missing"), "; ".join(f"{r['path']} {r['status']}" for r in bad)[:400], {"seal": seal, "pins": len(P), "files": res}

for d in sorted(glob.glob("road/row*")):
    m_ = re.match(r"road/row(\d+)_", d.replace(os.sep, "/"))
    if not (m_ and os.path.isdir(d)) or int(m_.group(1)) > 12: continue
    @check(f"d. road manifest: {os.path.basename(d)}", "V-1", "L1/L5")
    def _(d=d):
        mp = os.path.join(d, "MANIFEST.json")
        if not os.path.exists(mp): return "missing", f"not found: {mp}", {}
        m = json.load(open(mp, encoding="utf-8")); bad = []
        for f in m["files"]:
            p = os.path.join(d, f["copy"])
            if not os.path.exists(p) or sha(open(p, "rb").read()) != f["sha256"]: bad.append(f["copy"])
        ots = os.path.exists(os.path.join(d, "MANIFEST.sha256.ots"))
        det = {"files": len(m["files"]), "bytes": sum(f["bytes"] for f in m["files"]), "hash_only": len(m.get("hash_only", [])),
               "level": m["level"][:120], "manifest_ots": ots}
        if not m["files"]: return "missing", "manifest lists 0 files", det
        if bad: return "missing", f"{len(bad)} copies differ from their manifest: {bad[:3]}", det
        return "ok", "" if ots else "copies match; no MANIFEST.sha256.ots in the row folder", det


@check("d. cost law O25 (VISION_MISSION.md#L125)", "V-12", "G31")
def _():
    line = open("VISION_MISSION.md", encoding="utf-8").read().split("\n")[124]
    ok = "O25" in line and "1/((1" in line and "0.999999" in line
    return ("ok" if ok else "missing"), "" if ok else "line 125 does not hold O25's formula", {"line": line[:200]}


@check("e. letter.py equal to acct/opus55-soup3", "V-3", "G38")
def _():
    here = sha(open("src/rsoslang/core/letter.py", "rb").read())
    rc, _ = run(["git", "fetch", "-q", "origin", "acct/opus55-soup3"])
    there = sha(subprocess.run(["git", "show", "FETCH_HEAD:src/rsoslang/core/letter.py"], capture_output=True, timeout=60).stdout)
    return ("ok" if here == there else "missing"), "" if here == there else "differ", {"here": here, "soup3": there}


@check("f. gateway: one install every model call passes through", "V-2", "G2")
def _():
    g = open("PROJECT_RSOS_GATEWAY.md", encoding="utf-8").read()
    has_land = "def land(" in open("experiments/seed1/landing.py", encoding="utf-8").read()
    pkgs = {}
    for p in ("pyproject.toml", "protocol/pyproject.toml"):
        t = open(p, encoding="utf-8").read(); m = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M); pkgs[p] = m.group(1) if m else None
    gw_pkg = any(n and "gateway" in n.lower() for n in pkgs.values())
    d = {"landing.py land()": has_land, "packages": pkgs, "gateway_doc_lines": len(g.splitlines()),
         "fr_dockerfile": os.path.exists("experiments/seed1/fr/Dockerfile")}
    if has_land and gw_pkg: return "ok", "", d
    return "missing", ("specified (PROJECT_RSOS_GATEWAY.md) and built as a function (experiments/seed1/landing.py land()); "
                       "no installable gateway package (pip or Docker) that every model call passes through"), d


@check("g. genesis letter", "V-4", "G37")
def _():
    t = open("spec/seed_network/GENESIS_LETTER_DRAFT.txt", encoding="utf-8").read()
    draft = bool(re.search(r"\bdraft\b", t, re.I))
    fmt = re.search(r"^format:\s*(\S+)", t, re.M); k_fmt = "seed-letter/1"
    d = {"header_format": fmt.group(1) if fmt else None, "kernel_format": k_fmt, "draft_marked": draft,
         "final_file": os.path.exists("spec/seed_network/GENESIS_LETTER.txt")}
    cause = []
    if draft: cause.append("marked draft 0.1")
    if d["header_format"] != k_fmt: cause.append(f"its format {d['header_format']} differs from the kernel's {k_fmt}")
    if not d["final_file"]: cause.append("no final genesis letter file")
    return ("ok" if not cause else "missing"), "; ".join(cause), d


json.dump({"step": "SEED1-T-R0", "owner": "3 Dec 14:55", "checks": OUT,
           "ok": sum(c["status"] == "ok" for c in OUT), "missing": sum(c["status"] != "ok" for c in OUT)},
          open(sys.argv[1], "w", encoding="utf-8", newline="\n"), indent=1)
for c in OUT:
    print(f"{c['status']:8} {c['wall_s']:7.2f}s  {c['check']}  {c['cause'][:160]}")
