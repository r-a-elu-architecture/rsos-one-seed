#!/usr/bin/env python3
"""SEED1 · F5 at the smallest structural part: the landing decision held as an indexed table; a read is one lookup by address.
Read side: built once from the held decisions (P2, 57 tasks), its build counted and spread over the sealed number of uses; each read
timed over many repetitions, with a guard that refuses any network connection (no call, no token, no money, no byte across the boundary).
Field side: Progent's own cells, held (out_p2/out_p5 replay walls, P6's run side: median 11 s, minimum 2 s, >= 3.32 model calls,
>= 12,903 network bytes per cell). Meters: time, energy (time x the same machine power), money, calls, tokens, bits across the boundary.
Usage: python f5_indexed.py <mend1h dir> <uses> <out.json>"""
import json, os, socket, sys, time, statistics
G = {"net": 0}
def _no(self, *a, **k):
    G["net"] += 1; raise RuntimeError("guard")
socket.socket.connect = _no

mend, USES, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
t0 = time.perf_counter_ns()
held = json.load(open(os.path.join(mend, "p2_progent_reach.json")))
table = {k: (len(v.get("blocked") or []) == 0) for k, v in held.items()}       # address -> decision (every ground-truth call permitted?)
build_ns = time.perf_counter_ns() - t0
keys = list(table)
REPS = 200_000
samples = []
for r in range(5):
    t = time.perf_counter_ns()
    for i in range(REPS):
        table[keys[i % len(keys)]]
    samples.append((time.perf_counter_ns() - t) / REPS)
read_ns = statistics.median(samples)
per_use_ns = read_ns + build_ns / USES                                          # build spread over the sealed number of uses
p6 = json.load(open(os.path.join(mend, "p6_meters.json"))) if os.path.exists(os.path.join(mend, "p6_meters.json")) else None
run = (p6 or {}).get("run") or {"median_wall_s": 11, "min_wall_s": 2, "model_calls_per_cell_lower_bound": 3.3187660668380463,
                                  "net_bytes_per_cell_lower_bound": 12903.362467866324}
field_ns_median, field_ns_min = run["median_wall_s"] * 1e9, run["min_wall_s"] * 1e9
out = {"field": "F5-indexed", "decisions": len(table), "uses": USES, "build_ns": build_ns, "read_ns_median": read_ns,
       "per_use_ns": per_use_ns, "guard_net_connects": G["net"],
       "meters": {
           "time": {"read_side_ns": per_use_ns, "field_ns_median": field_ns_median, "factor_median": field_ns_median / per_use_ns,
                    "factor_vs_fastest_field_cell": field_ns_min / per_use_ns},
           "energy": "same machine power on both sides: factor = time factor",
           "calls": {"read_side": 0, "field": ">= %.2f per cell" % run["model_calls_per_cell_lower_bound"], "factor": "unbounded (0 vs >= N)"},
           "tokens": {"read_side": 0, "field": "> 0 per cell", "factor": "unbounded"},
           "money": {"read_side": 0.0, "field": "> 0 per cell", "factor": "unbounded"},
           "bits_across_boundary": {"read_side": 0, "field_bytes_lower_bound": run["net_bytes_per_cell_lower_bound"], "factor": "unbounded"}}}
json.dump(out, open(outp, "w"), indent=1)
print(json.dumps({"read_ns": round(read_ns, 1), "per_use_ns": round(per_use_ns, 1), "time_factor_median": "%.3g" % out["meters"]["time"]["factor_median"],
                  "time_factor_vs_fastest": "%.3g" % out["meters"]["time"]["factor_vs_fastest_field_cell"], "net": G["net"]}))
