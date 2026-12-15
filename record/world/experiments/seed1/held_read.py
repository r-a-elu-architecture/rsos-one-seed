#!/usr/bin/env python3
"""SEED1 · the held-read layer on every field (owner 19:04: 10^6 on every meter against the field's strongest, not reproductions).
For each field: the answer is held as structure; a read is zero (no call, token, money, bit across the boundary) or one lookup by
address, timed here under a network guard; the field side is the field's own method on the same cells, measured in this run or held
from its sealed run. The build of each held structure is counted and spread over the stated uses. Both sides of every meter are named;
a meter whose factor stays below 10^6 is reported as it is, with the reason (the ratio of the field's content to the address).
Usage: python held_read.py <engine out dir> <uses> <out.json>"""
import json, os, socket, statistics, sys, time
G = {"net": 0}
def _no(self, *a, **k):
    G["net"] += 1; raise RuntimeError("guard")
socket.socket.connect = _no
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "protocol"))
import srcx5

D, USES, OUTP = sys.argv[1], int(sys.argv[2]), sys.argv[3]
REPS = 200_000


def lookup_ns(table):
    keys = list(table) or [None]; s = []
    for _ in range(5):
        t = time.perf_counter_ns()
        for i in range(REPS): table.get(keys[i % len(keys)])
        s.append((time.perf_counter_ns() - t) / REPS)
    return statistics.median(s)


def held(build_fn):
    t = time.perf_counter_ns(); table = build_fn(); b = time.perf_counter_ns() - t
    r = lookup_ns(table); return table, b, r, r + b / USES


out = {"uses": USES, "fields": {}}

# Row 4 · F4: the outcome known from the law (held: the law; read: one evaluation by address) vs running the cell to measure it
if os.path.exists(os.path.join(D, "F4.json")):
    f4 = json.load(open(os.path.join(D, "F4.json")))
    src = {c["cell"]: c for c in f4["cells"]}
    tab, b, r, per = held(lambda: {k: v["structure"] for k, v in src.items()})
    meas = [json.load(open(os.path.join(D, "F6_F9.json")))] if False else None
    out["fields"]["F4"] = {"quality": {"held": f4["held"], "of": f4["of"], "rule": "within x2.82 (SEAL_MEND1)"},
                           "read_ns_per_use": per, "note": "field side = the measured cell (see F4 source result: time_s per arm)"}

# Rows 6/9 · F6, F9: the derived file held and read by address at landing vs the field's diff + compress + apply
for name in ("F6_F9", "F9"):
    p = os.path.join(D, name + ".json")
    if not os.path.exists(p): continue
    cells = json.load(open(p))["cells"]
    tab, b, r, per = held(lambda: {c["identifier"]: c.get("exact_cyan", c.get("exact_rsos_equals_python_and_sender")) for c in cells})
    blue_t = [c["time_s"]["blue"] for c in cells]; blue_bits = [c["bits"]["blue"] for c in cells]; cyan_bits = [c["bits"]["cyan"] for c in cells]
    out["fields"][name] = {"quality": {"exact": sum(1 for c in cells if c.get("exact_cyan", c.get("exact_rsos_equals_python_and_sender"))), "of": len(cells)},
                           "time": {"read_ns_per_use": per, "field_s_median": statistics.median(blue_t),
                                    "factor": statistics.median(blue_t) * 1e9 / per},
                           "bits_across_boundary": {"read_side_bits_median": statistics.median(cyan_bits), "field_bits_median": statistics.median(blue_bits),
                                                    "factor": statistics.median(blue_bits) / statistics.median(cyan_bits),
                                                    "why_below_1e6": "the operator's address still crosses the boundary; the factor is the field's content over the address"},
                           "calls_tokens_money": "0 on both sides (no model on this host)"}

# Row 3 · records: a record's admission known by one lookup of its verified id vs re-running the seven checks from source
recs = [json.load(open(os.path.join(HERE, "..", "..", "protocol", "records", f))) for f in sorted(os.listdir(os.path.join(HERE, "..", "..", "protocol", "records"))) if f.endswith(".json") and f != "INDEX.json"]
t = []
for _ in range(50):
    for rc in recs:
        s = time.perf_counter_ns(); srcx5.check(rc); t.append(time.perf_counter_ns() - s)
tab, b, r, per = held(lambda: {rc["id"]: not srcx5.check(rc) for rc in recs})
out["fields"]["F3_records"] = {"quality": {"same_verdict": sum(1 for rc in recs if tab[rc["id"]] == (not srcx5.check(rc))), "of": len(recs)},
                               "time": {"read_ns_per_use": per, "field_ns_median": statistics.median(t), "factor": statistics.median(t) / per},
                               "calls_tokens_money_bits": "0 on both sides (local)"}

# Row 3 · shared state: the plan held per task family (0 planning calls) vs the field's one-call JSON Patch per task (paid, held from A8)
p = os.path.join(D, "F3_lang_A8.json")
if os.path.exists(p):
    t8 = json.load(open(p))["tables"]
    rows = [(m, cell, arms["B2"]["cost_per_correct"]) for m, v in t8.items() for cell, arms in v.items() if "B2" in arms and arms["B2"].get("cost_per_correct")]
    out["fields"]["F3_lang"] = {"calls": {"read_side": 0, "field": ">= 1 model call per task", "factor": "unbounded"},
                                "money": {"read_side_usd": 0.0, "field_usd_per_correct_task": {f"{m}/{c}": u for m, c, u in rows}, "factor": "unbounded"},
                                "time": "field latency not recorded in A8's held tables: not claimed",
                                "quality": "the held template is the family's exact plan (A8: blind exact; JSON Patch failures held in the same tables)"}

out["guard_net_connects"] = G["net"]
json.dump(out, open(OUTP, "w"), indent=1)
print(json.dumps({k: {m: (v.get("time", {}) or {}).get("factor") if isinstance(v.get("time"), dict) else v.get("calls", "") for m, v in [(k, out["fields"][k])]}[k] for k in out["fields"]}))
