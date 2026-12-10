"""ROW08I build: IQAE with equal targets as shipped (experiments/cyan1/frame2_inherited.py, frozen, imported unchanged)
estimates each of row 8's 192 amplitudes (32 recorded FRAME laws x 6 positions: a task's mean is mu[i] = L[j][0][i],
row08_frame.laws) at eps 1e-6, R = 64 repetitions. Every estimate is one line written and flushed as it finishes:
{law, position, eps, rep, est, queries, seconds}; the value is IQAE's estimate, never the true mean. Each estimate has its
own seed (law, position, rep, 4051), so a round stopped by its timeout resumes exactly at the next unheld estimate.
$0, no model call.

modes: round K OUT_DIR    process K of 4: the amplitudes with index % 4 == K, skipping every held (law, position, rep)
       merge OUT_DIR      every letter (src/rsoslang/core/letter.py, unchanged) into library.jsonl, sha256 and build.json
Fields: law position eps rep est queries seconds
"""
import glob, hashlib, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
C1 = os.path.join(ROOT, "experiments", "cyan1")
sys.path[:0] = [C1, os.path.join(C1, "rows"), os.path.join(ROOT, "src")]
import frame2_inherited as F2  # noqa: E402  frozen, unchanged

EPS = 1e-6


def laws():
    L = []
    for f in ("RESULTS_FRAME1_parent.json", "RESULTS_FRAME2_parent.json"):
        d = json.load(open(os.path.join(F2.HERE, f))); rows = d["rows"] if "rows" in d else d.get("cells", d)
        rows = rows if isinstance(rows, list) else list(rows.values())
        L += [np.array(r["mu"]) for r in rows]
    return L


def held(out_dir):
    h = set()
    for p in glob.glob(os.path.join(out_dir, "letters_p*.jsonl")):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                x = json.loads(l); h.add((x["law"], x["position"], x["rep"]))
    return h


def round_(k, out_dir):
    L = laws(); have = held(out_dir)
    keys = [(j, i) for j in range(len(L)) for i in range(len(L[0]))]
    mine = [key for n, key in enumerate(keys) if n % 4 == k]
    f = open(os.path.join(out_dir, f"letters_p{k}.jsonl"), "a", encoding="utf-8")
    done = 0
    for j, i in mine:
        a = float(np.clip((1 + L[j][i]) / 2, 0, 1))
        for r in range(F2.R):
            if (j, i, r) in have:
                continue
            t = time.perf_counter()
            est, q = F2.iqae(a, EPS / 2, np.random.default_rng([j, i, r, 4051]), F2.alpha_for(EPS))
            f.write(json.dumps({"law": j, "position": i, "eps": EPS, "rep": r, "est": float(est), "queries": float(q),
                                "seconds": time.perf_counter() - t}) + "\n")
            f.flush(); done += 1
    print("process", k, "new letters", done)


def merge(out_dir):
    from rsoslang.core.letter import Library
    rows = {}
    for p in glob.glob(os.path.join(out_dir, "letters_p*.jsonl")):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                x = json.loads(l); rows[(x["law"], x["position"], x["rep"])] = x
    L = laws(); expect = len(L) * len(L[0]) * F2.R
    lib, book = Library(), f"row08i/iqae-equal/eps={EPS}"
    for key in sorted(rows):
        x = rows[key]
        lib.write(book, (x["law"], x["position"], repr(EPS), x["rep"]), repr(x["est"]), writer="IQAE equal (frame2_inherited)")
    lines = [json.dumps({"law": k[0], "position": k[1], "eps": EPS, "rep": k[2], "est": rows[k]["est"], "queries": rows[k]["queries"],
                         "seconds": rows[k]["seconds"]}, sort_keys=True) for k in sorted(rows)]
    body = ("\n".join(lines) + "\n").encode("utf-8")
    open(os.path.join(out_dir, "library.jsonl"), "wb").write(body)
    sha = hashlib.sha256(body).hexdigest()
    open(os.path.join(out_dir, "library.sha256"), "w", encoding="utf-8", newline="\n").write(f"{sha}  library.jsonl\n")
    secs = [rows[k]["seconds"] for k in rows]
    per_amp = {}
    for (j, i, r), x in rows.items():
        per_amp.setdefault((j, i), []).append(x)
    meta = {"letters": len(rows), "expected": expect, "complete": len(rows) == expect, "amplitudes": len(per_amp),
            "estimate_seconds_total": sum(secs), "estimate_seconds_max": max(secs) if secs else None,
            "queries_total": sum(rows[k]["queries"] for k in rows), "library_sha256": sha, "library_bytes": len(body),
            "letters_in_library": len(lib.letters(book)),
            "per_amplitude_mean_queries": {f"{j},{i}": float(np.mean([x["queries"] for x in v])) for (j, i), v in sorted(per_amp.items())}}
    json.dump(meta, open(os.path.join(out_dir, "build.json"), "w"), indent=1)
    print(json.dumps({k: meta[k] for k in ("letters", "expected", "complete", "amplitudes", "estimate_seconds_total",
                                           "estimate_seconds_max", "queries_total", "library_sha256", "library_bytes")}))


if __name__ == "__main__":
    if sys.argv[1] == "round":
        round_(int(sys.argv[2]), sys.argv[3])
    else:
        merge(sys.argv[2])
