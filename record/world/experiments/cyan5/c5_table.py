"""CYAN5: the whole table, one line per row, three colours (turquoise twin, blue strongest arm per meter, cyan), five
meters, parity, the triangle check (T/B = T/C x C/B), the assembly, the level; then a passport per row.
  python c5_table.py dev|run OUT.md OUT.json"""
import glob, hashlib, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); C1 = os.path.join(HERE, "..", "cyan1"); C4 = os.path.join(HERE, "..", "cyan4")
WATTS, TARIFF = 65.0, 0.20
M = ("bits", "tokens", "time", "energy", "money")
SHARED = {"1p", "6"}
ROWS2 = ["1p", "2", "3", "3n", "4", "5", "6", "7", "7d", "8", "11", "12"]
ASM = {   # transferred / where read / how read, per row (the assembly; counts from the record)
    "1p": ("the question's address", "the session WHITE of the documents (held)", "lookup; DEFICIT: the model reads the documents"),
    "2": ("the question's address", "the held plan", "lookup; DEFICIT: ReWOO's planner, tools and solver"),
    "3": ("the series' address", "the held change points of the development series", "lookup; DEFICIT: the segmentation pass"),
    "3n": ("the recording's address", "the held behaviour states", "lookup; DEFICIT: the segmentation pass"),
    "4": ("the cell's address", "the held change signatures", "lookup; DEFICIT: the hypothesis refits"),
    "5": ("the state's address", "the held policy table", "nearest held state; DEFICIT: the controller's own solve"),
    "6": ("the seed's address", "the held generator", "replay from the seed; DEFICIT: the amplitudes"),
    "7": ("the configuration's address", "the held failure model", "lookup; DEFICIT: repeated trials"),
    "7d": ("the configuration's address in its state", "the held failure model per state", "lookup; DEFICIT: repeated trials"),
    "8": ("the cell's address", "the held weighted sum", "lookup; DEFICIT: the queries"),
    "11": ("the question's address", "the group's held answer", "lookup; DEFICIT: the members' reads and the vote"),
    "12": ("the law's address", "the held law form", "lookup; DEFICIT: the symbolic search"),
    "git": ("1 tip id + 4k syndromes", "the receiver's held syndromes of the record", "one solve: Berlekamp-Massey, Cantor-Zassenhaus roots, values; each change named as its operator (kick, relation, order) at its place"),
    "macro": ("prefix statistics + max-tree nodes", "the host's statistics kept as written", "max-tree descent (kicks); score profile search (operator, relation); each break named as its operator at its onset"),
    "squad": ("the question's state (one encoder pass) + the address", "the held (sentence minus particle) states in the reader's own representation", "SELECT inverted: the nearest held state; the particle is the answer; DEFICIT: the reader on the paragraph"),
}

def loc(t): e = t * WATTS; return {"time": t, "energy": e, "money": e / 3.6e6 * TARIFF}
def ratio(a, b):
    out = {}
    for k in M:
        x, y = a.get(k), b.get(k)
        out[k] = None if (x in (None, 0) and y in (None, 0)) else (math.inf if not y else (x or 0) / y)
    return out

def level(cb, ok):
    v = [x for x in cb.values() if x is not None]
    if not ok or not v: return "not shown"
    if min(v) >= 1e22: return "unprecedented"
    if min(v) > 1: return "strong"
    return "not shown"

def row2(mode, tag):
    R = json.load(open(os.path.join(C1, f"RESULTS_CYAN1_{mode}{tag}.json"))); RAW = json.load(open(os.path.join(C1, f"RAW_OUTPUTS_CYAN1_{mode}{tag}.json")))
    out = {}
    for rec in R["rows"]:
        n = str(rec["row"])
        if "meters" not in rec: out[n] = {"crash": rec}; continue
        raw = RAW.get(n) or {}; notes = raw.get("notes", {}); tasks = []
        def take(d):
            for c in d.get("cells", []) if isinstance(d, dict) else []:
                if isinstance(c, dict) and "task" in c: tasks.append((json.dumps(c["task"]), json.dumps(c.get("existing", {}).get("answer"), default=str)))
        take(notes)
        for k in ("energy", "quantum", "rebuild", "amplitudes"): take(notes.get(k, {}))
        held = {k: v for k, v in tasks}; import time as _t; t0 = _t.perf_counter(); _ = [held[k] for k, _v in tasks]; ts = _t.perf_counter() - t0
        N = max(len(tasks), 1); ab = math.ceil(math.log2(max(N, 2)))
        B = rec["meters"]["existing"]; C = rec["meters"]["structure"]
        T = {"bits": float(ab if n in SHARED else ab * N) if B.get("bits") else 0.0, "tokens": 0.0, **loc(ts)}
        cb = ratio(B, C); tb = ratio(B, T); tc = ratio(C, T)
        ok = bool(rec["parity"]); dl = notes.get("deficit_tasks")
        out[n] = {"T": T, "B": B, "C": C, "C/B": cb, "T/B": tb, "T/C": tc, "parity": ok, "data": rec.get("data"), "counts_toward_level": rec.get("counts_toward_level"),
                  "tasks": len(tasks), "deficit": dl, "level": level(cb, ok) if rec.get("counts_toward_level", 1) else "reproduction only (seen data)",
                  "passport": {"inputs": len(rec["inputs_sha256"]), "canonical": rec["output_sha256_canonical"], "raw": rec["output_sha256_raw"], "rerun": rec["rerun"], "seconds": rec.get("seconds")}}
    return out

def git(path):
    r = json.load(open(path)); cs = r["cells"]; n = len(cs); ab = math.ceil(math.log2(max(n, 2)))
    C = {"bits": sum(c["cyan"].get("bits_transferred", 0) for c in cs), "tokens": 0.0, **loc(sum(c["cyan"].get("receiver_solve_s", 0) + c["write_time_host_maintenance_s"] for c in cs))}
    arms = {"bisect": ({"bits": 160.0 * sum(c["bisect"]["id_comparisons"] for c in cs), "tokens": 0.0, **loc(sum(c["bisect"]["time_s"] for c in cs))}, all(c["bisect_ok"] for c in cs)),
            "tree diff": ({"bits": 160.0 * sum(c["treediff"]["digests_read"] for c in cs), "tokens": 0.0, **loc(sum(c["treediff"]["host_tree_build_s"] + c["treediff"]["descend_s"] for c in cs))}, all(c["treediff_ok"] for c in cs)),
            "Minsky-Trachtenberg": ({"bits": 61.0 * sum(c["mt_evaluations"] for c in cs), "tokens": 0.0, **loc(sum(c["mt"]["receiver_s"] + c["write_time_host_maintenance_s"] for c in cs))}, all(c["mt_places_ok"] for c in cs))}
    dd = [c for c in cs if "ddmin" in c]
    if dd:
        f = n / len(dd); arms["ddmin (scaled from its cells)"] = ({"bits": 160.0 * sum(c["ddmin"]["tests"] for c in dd) * f, "tokens": 0.0, **loc(sum(c["ddmin"]["time_s"] for c in dd) * f)}, all(c["ddmin_places_ok"] for c in dd))
    ok_arms = {k: v for k, (v, ok) in arms.items() if ok}
    B = {k: min(v[k] for v in ok_arms.values()) for k in M} if ok_arms else {k: None for k in M}
    who = {k: min(ok_arms, key=lambda a: ok_arms[a][k]) for k in ("bits", "time")} if ok_arms else {}
    T = {"bits": float(ab * n), "tokens": 0.0, **loc(sum(c["twin_s"] for c in cs))}
    ok = all(c["cyan_ok"] for c in cs); cb = ratio(B, C)
    return {"T": T, "B": B, "C": C, "C/B": cb, "T/B": ratio(B, T), "T/C": ratio(C, T), "parity": ok, "data": "fresh", "tasks": n,
            "blue_arms": {k: {"ok": ok_, **v} for k, (v, ok_) in arms.items()}, "blue_per_meter": who, "level": level(cb, ok),
            "cyan_named": sum(c["cyan_ok"] for c in cs), "passport": {"file": os.path.basename(path), "sha256": sha(path)}}

def macro(path):
    r = json.load(open(path)); cs = r["cells"]; n = len(cs); ab = math.ceil(math.log2(max(n, 2)))
    C = {"bits": float(sum(c["cyan"]["prefix_reads"] * 283 * 64 + c["cyan"]["tree_nodes_read"] * 128 for c in cs)), "tokens": 0.0, **loc(sum(c["cyan"]["time_s"] + c["host_write_s"] for c in cs))}
    B = {"bits": float(n * 202 * 6 * 64), "tokens": 0.0, **loc(sum(c["bp"]["time_s"] for c in cs))}
    T = {"bits": float(ab * n), "tokens": 0.0, **loc(sum(c["twin_s"] for c in cs))}
    cn, bn, of = sum(c["cyan_named"] for c in cs), sum(c["bp_named"] for c in cs), sum(c["of"] for c in cs); ok = cn >= bn; cb = ratio(B, C)
    return {"T": T, "B": B, "C": C, "C/B": cb, "T/B": ratio(B, T), "T/C": ratio(C, T), "parity": ok, "data": "fresh", "tasks": n,
            "named": {"cyan": cn, "bai_perron": bn, "twin": sum(c["twin_named"] for c in cs), "of": of}, "level": level(cb, ok),
            "passport": {"file": os.path.basename(path), "sha256": sha(path)}}

def squad(path):
    r = json.load(open(path)); n = r["notes"]; cy = r["cells"][0]["structure"]; bl = r["cells"][0]["existing"]; T = n["turquoise"]
    C = {k: cy[k] for k in M}; B = {k: bl[k] for k in M}; ok = bool(r["cells"][0]["quality_parity"]); cb = ratio(B, C)
    return {"T": {k: T[k] for k in M}, "B": B, "C": C, "C/B": cb, "T/B": ratio(B, T), "T/C": ratio(C, T), "parity": ok, "data": "fresh" if "dev" not in path else "development",
            "tasks": len(n["cells"]), "quality": n["quality_mean_f1_em"], "levels": n["levels_opened"], "level": level(cb, ok),
            "passport": {"file": os.path.basename(path), "sha256": sha(path)}}

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def f(x):
    if x is None: return "n/a"
    if x == math.inf: return "inf"
    return f"{x:.3g}"

def identity(row):
    bad = []
    for k in M:
        a, b, c = row["T/B"][k], row["T/C"][k], row["C/B"][k]
        if None in (a, b, c) or math.inf in (a, b, c): continue
        if abs(a - b * c) > 1e-6 * max(abs(a), 1e-12): bad.append(k)
    return "holds" if not bad else "differs on " + ",".join(bad)

def main():
    mode, out_md, out_js = sys.argv[1], sys.argv[2], sys.argv[3]; sfx = "dev" if mode == "dev" else "run"; tab = {}
    try: tab.update(row2(mode, f"_c5{sfx}"))
    except Exception as e: tab["CYAN2 rows"] = {"crash": str(e)}
    for extra in (f"_c5{sfx}_r7", f"_c5{sfx}_r7d"):                 # rows 7 and 7d run alone, last (CYAN2's sealed order)
        if os.path.isfile(os.path.join(C1, f"RESULTS_CYAN1_{mode}{extra}.json")): tab.update(row2(mode, extra))
    for name, fn, p in (("git", git, os.path.join(HERE, f"{'DEV' if mode == 'dev' else 'RESULTS'}_C5_GIT.json")),
                        ("macro", macro, os.path.join(HERE, f"{'DEV' if mode == 'dev' else 'RESULTS'}_C5_MACRO.json")),
                        ("squad", squad, os.path.join(HERE, f"{'DEV' if mode == 'dev' else 'RESULTS'}_C5_SQUAD.json"))):
        try: tab[name] = fn(p)
        except Exception as e: tab[name] = {"crash": f"{type(e).__name__}: {e}"}
    for v in tab.values():
        if "T/B" in v: v["triangle"] = identity(v)
    json.dump(tab, open(out_js, "w", newline="\n"), indent=1, default=lambda x: "inf" if x == math.inf else str(x))
    L = [f"# {'DEVELOPMENT TABLE' if mode == 'dev' else 'RESULTS'} CYAN5 ({'development cells' if mode == 'dev' else 'fresh cells'}; every number as it came out [measured])", "",
         "Meters per row: bits / tokens / time s / energy J / money USD. T = turquoise (the twin holds the generator, by construction), "
         "B = blue (the arm with the least work per meter at parity), C = cyan. Ratios are B over the other arm (above 1: less work than blue).", "",
         "| Row | Data | Tasks | T meters | B meters | C meters | C/B | T/B | T/C | Parity | Triangle | Level |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in ROWS2 + ["git", "macro", "squad"]:
        v = tab.get(k)
        if v is None: continue
        if "crash" in v: L.append(f"| {k} | crash | | | | | | | | | | {str(v['crash'])[:120]} [measured] |"); continue
        m3 = lambda d: " / ".join(f(d.get(x)) for x in M)
        L.append(f"| {k} | {v.get('data')} | {v.get('tasks')} | {m3(v['T'])} | {m3(v['B'])} | {m3(v['C'])} | {m3(v['C/B'])} | {m3(v['T/B'])} | {m3(v['T/C'])} | {'yes' if v['parity'] else 'no'} | {v.get('triangle')} | {v['level']} |")
    L += ["", "## Assembly per row (transferred; where read; how read; counts per colour)", "",
          "| Row | Transferred | Where read | How read | Counts (T / C / B) |", "|---|---|---|---|---|"]
    for k in ROWS2 + ["git", "macro", "squad"]:
        v = tab.get(k) or {}; a = ASM[k]
        if "crash" in v: continue
        if k in ROWS2: cnt = f"T: 1 lookup per task ({'one address per session' if k in SHARED else 'one address per task'}); C: {v.get('tasks')} tasks, {v.get('deficit')} at DEFICIT; B: every task through the arm"
        elif k == "git": cnt = f"T: 1 lookup per cell; C: {f(v['C']['bits'])} bits in all, positions scanned 0; B: " + "; ".join(f"{n_}: {f(x['bits'])} bits" for n_, x in v["blue_arms"].items())
        elif k == "macro": cnt = f"T: 1 lookup per cell; C: {f(v['C']['bits'])} bits of statistics read; B: the record once per cell ({f(v['B']['bits'])} bits); named C {v['named']['cyan']}, B {v['named']['bai_perron']}, T {v['named']['twin']} of {v['named']['of']}"
        else: cnt = f"T: 1 lookup per question; C: {v['levels']}; B: 1 paragraph per question (reader), 1 call per question (RAG); F1/EM {json.dumps({x: [round(y, 3) for y in z] for x, z in v['quality'].items()})}"
        L.append(f"| {k} | {a[0]} | {a[1]} | {a[2]} | {cnt} [measured] |")
    L += ["", "## Passports", ""]
    for k in ROWS2 + ["git", "macro", "squad"]:
        v = tab.get(k)
        if v and "passport" in v: L.append(f"- **{k}:** " + "; ".join(f"{a}: {b}" for a, b in v["passport"].items()) + " [measured]")
    open(out_md, "w", newline="\n", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L[:22]))

if __name__ == "__main__":
    main()
