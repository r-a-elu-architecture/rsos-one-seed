"""ROW08I unit: one task amplitude x 64 IQAE repetitions (equal targets, eps 1e-6, frame2_inherited.iqae as shipped,
imported unchanged), timed in each of 4 processes started at once, so the build's split is sized from a measurement
under its own load. $0, no model call.

usage: python measure_unit.py LAW_ID POSITION OUT_JSON
Fields: law position reps seconds seconds_per_estimate queries_mean
"""
import json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
C1 = os.path.join(ROOT, "experiments", "cyan1")
sys.path[:0] = [C1, os.path.join(C1, "rows")]
import frame2_inherited as F2  # noqa: E402  frozen, unchanged

EPS = 1e-6
j, i, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
L = []
for f in ("RESULTS_FRAME1_parent.json", "RESULTS_FRAME2_parent.json"):
    d = json.load(open(os.path.join(F2.HERE, f))); rows = d["rows"] if "rows" in d else d.get("cells", d)
    rows = rows if isinstance(rows, list) else list(rows.values())
    L += [np.array(r["mu"]) for r in rows]
a = float(np.clip((1 + L[j][i]) / 2, 0, 1))
rng = np.random.default_rng([j, i, 0, 4051])
t0 = time.time(); qs = []
for _ in range(F2.R):
    est, q = F2.iqae(a, EPS / 2, rng, F2.alpha_for(EPS)); qs.append(q)
sec = time.time() - t0
json.dump({"law": j, "position": i, "reps": F2.R, "seconds": round(sec, 3), "seconds_per_estimate": sec / F2.R,
           "queries_mean": float(np.mean(qs)), "laws_total": len(L), "positions": len(L[0])}, open(out, "w"), indent=1)
print(j, i, "seconds", round(sec, 2), "per estimate", round(sec / F2.R, 4))
