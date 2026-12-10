"""ROW08I: row 8, one structure, many representations (SEAL_ROW08I.md). Classical simulation, $0, no model call.

Held: out_held/library.jsonl (sha256 checked before use): IQAE's 64 estimates of each of row 8's 192 amplitudes
(law, position), eps 1e-6, as letters (src/rsoslang/core/letter.py, unchanged), with IQAE's own queries per estimate.
Cells: N = 32,000,000 fresh cells, each six (law, position) tasks with row08_frame's own law and weight draw (law index
uniform over the 32 laws per position, weights uniform 0.5-2 normalised), vectorised from a generator seeded by the seal's
hash (process k, chunk c). Each cell is a representation: per repetition, its estimate is assembled from its six held
letters, 0 queries. Truth: the host's true means.
RMSE per cell: frame2's own formula, sqrt(mean_r sum_i w_i (2 est_i - 1 - mu_i)^2); exactly, by linearity,
RMSE^2(cell) = sum_i w_i m(law_i, i), m = the held amplitude's own mean over r of (2 est - 1 - mu)^2.
IQAE alone per cell (held from the build, never re-run): sum_i qbar(law_i, i), qbar = the amplitude's mean queries per
estimate; time = queries x 1e-4 s (row 8); energy and money by cyan1.Meter (row 8's units).

modes: time K OUT_JSON                  one 1,000,000-cell chunk, timed under load, no RMSE kept (the Wall unit)
       cells SEAL_COMMIT K NPROC OUT_JSONL   process K's share of N, one summary line written per chunk as it finishes
       score SEAL_COMMIT RUN_STARTED_ISO
Fields: n fails max_rmse sum_rmse sum_queries_alone seconds
"""
import glob, hashlib, json, os, subprocess, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
C1 = os.path.join(ROOT, "experiments", "cyan1")
HELD = os.path.join(HERE, "out_held")
OUT = os.path.join(HERE, "out_run")
SEAL = "experiments/row08i/SEAL_ROW08I.md"
LIB_SHA = "503834e6a27a4cf08dad8652cb10177a05cab3c179d0decb2671c462ec0c7a74"
EPS, SHOT, N, CHUNK = 1e-6, 1e-4, 32_000_000, 1_000_000
GENESIS = "sha256:c0abb9a7ab3b8559ca740ede41c3c7581dd2ef7ac72537f150c9a1f05d2c9155"
sys.path[:0] = [C1, os.path.join(C1, "rows"), os.path.join(HERE)]


def held_arrays():
    body = open(os.path.join(HELD, "library.jsonl"), "rb").read()
    assert hashlib.sha256(body).hexdigest() == LIB_SHA, "held library bytes differ from the build"
    import build_amplitudes as B
    L = B.laws(); J, I = len(L), len(L[0])
    sq, q, cnt = np.zeros((J, I)), np.zeros((J, I)), np.zeros((J, I))
    for line in body.decode("utf-8").splitlines():
        x = json.loads(line); j, i = x["law"], x["position"]
        sq[j, i] += (2 * x["est"] - 1 - L[j][i]) ** 2; q[j, i] += x["queries"]; cnt[j, i] += 1
    assert (cnt == 64).all(), "every amplitude must hold 64 letters"
    return sq / cnt, q / cnt, float(q.sum()), J, I


def seed_of(commit):
    b = subprocess.run(["git", "show", f"{commit}:{SEAL}"], cwd=ROOT, capture_output=True).stdout
    return int(hashlib.sha256(b).hexdigest()[:16], 16)


def chunk(m, qbar, rng, n, J, I):
    lid = rng.integers(J, size=(n, I))                      # row08_frame's draw: a law index per position
    w = rng.uniform(0.5, 2.0, size=(n, I)); w /= w.sum(axis=1, keepdims=True)
    pos = np.arange(I)
    rm = np.sqrt((w * m[lid, pos]).sum(axis=1))             # frame2's weighted RMSE, exact by linearity
    qa = qbar[lid, pos].sum(axis=1)                          # IQAE alone, one estimate of the cell
    return rm, qa


def mode_time(k, out):
    m, qbar, _, J, I = held_arrays()
    rng = np.random.default_rng([999999, k])               # a timing seed, not the sealed draw; nothing but time kept
    t = time.perf_counter(); chunk(m, qbar, rng, CHUNK, J, I); sec = time.perf_counter() - t
    json.dump({"process": k, "cells": CHUNK, "seconds": sec}, open(out, "w"))
    print("time process", k, "chunk of", CHUNK, "cells", round(sec, 3), "s")


def mode_cells(commit, k, nproc, out):
    m, qbar, _, J, I = held_arrays()
    base = seed_of(commit); per = N // nproc; chunks = per // CHUNK
    f = open(out, "w", encoding="utf-8")
    for c in range(chunks):
        t = time.perf_counter()
        rm, qa = chunk(m, qbar, np.random.default_rng([base, k, c]), CHUNK, J, I)
        f.write(json.dumps({"process": k, "chunk": c, "n": int(rm.size), "fails": int((rm > EPS).sum()),
                            "max_rmse": float(rm.max()), "sum_rmse": float(rm.sum()), "sum_queries_alone": float(qa.sum()),
                            "seconds": time.perf_counter() - t}) + "\n")
        f.flush()
    print("cells process", k, "chunks", chunks)


def mode_score(commit, started):
    import cyan1
    m, qbar, build_q, J, I = held_arrays()
    rows = [json.loads(l) for p in sorted(glob.glob(os.path.join(OUT, "cells_p*.jsonl"))) for l in open(p, encoding="utf-8") if l.strip()]
    n = sum(r["n"] for r in rows); fails = sum(r["fails"] for r in rows); mx = max(r["max_rmse"] for r in rows)
    q_alone = sum(r["sum_queries_alone"] for r in rows); read_s = sum(r["seconds"] for r in rows)
    amp_rmse = np.sqrt(m)
    level = ("cyan (parity: weighted RMSE <= eps on every one of the N cells)" if n == N and fails == 0 else
             "not reached: unread cells" if n < N else "not reached: weighted RMSE > eps on some cells")

    def meter(seconds):
        x = cyan1.Meter(); x.seconds = seconds; return x.read()
    alone, build = meter(q_alone * SHOT), meter(build_q * SHOT)
    r = 1 - (J * I) / (6 * N)
    res = {"seal": commit, "started": started, "level": level, "N": N, "cells_read": n, "fails": fails, "max_rmse": mx,
           "mean_rmse": sum(r_["sum_rmse"] for r_ in rows) / max(1, n), "eps": EPS,
           "held_amplitude_rmse": {"max": float(amp_rmse.max()), "median": float(np.median(amp_rmse)), "over_eps": int((amp_rmse > EPS).sum())},
           "queries": {"iqae_alone_total": q_alone, "iqae_alone_per_cell_mean": q_alone / max(1, n), "held_build_total": build_q,
                       "per_cell_with_held_letters": 0},
           "factor": {"per_cell": "unbounded (0 queries against IQAE's queries)",
                      "aggregate_per_delivered_estimate": q_alone / build_q,
                      "aggregate_repetition_matched": 64 * q_alone / build_q},
           "time_s": {"iqae_alone": q_alone * SHOT, "held_build": build_q * SHOT, "read_all_cells_measured": read_s},
           "meters_iqae_alone": alone, "meters_held_build": build,
           "cost_law_O25": {"r": r, "factor_at_r": 1 / (1 - r), "N_for_1e6": int(1e6 * J * I / 6),
                            "time_c_read_over_c_full": (read_s / max(1, n)) / ((q_alone / max(1, n)) * SHOT)},
           "calls_made": 0, "spend_usd": 0.0, "chunks": rows}
    json.dump(res, open(os.path.join(HERE, "RESULTS_row08i.json"), "w"), indent=1)
    g = lambda v: f"{v:.4g}"  # noqa: E731
    fa = res["factor"]
    L_ = [f"# RESULTS · ROW 08I · one structure, many representations (seal {commit[:7]}, OTS-stamped and pushed before the run; run started {started})",
          "",
          "Read against SEAL_ROW08I.md §3 by run_row08i.py; every number from RESULTS_row08i.json and out_run/cells_p*.jsonl. Classical simulation, $0, 0 model calls; the held library's sha256 checked before use.",
          f"Cells read: {n:,} of {N:,}. Weighted RMSE (frame2's formula, against the host's true means): cells over eps {fails:,}; maximum {g(mx)}; mean {g(res['mean_rmse'])}; eps {EPS}.",
          f"The held amplitudes' own RMSE (over their 64 letters): maximum {g(res['held_amplitude_rmse']['max'])}, median {g(res['held_amplitude_rmse']['median'])}, over eps {res['held_amplitude_rmse']['over_eps']} of 192.",
          "",
          f"**Level: {level}**",
          "",
          "| Meter (all N cells) | IQAE alone (held per-amplitude units, never re-run) | Held letters (the build, once; the cells at 0 queries) | Factor |",
          "|---|---|---|---|",
          f"| Queries | {g(q_alone)} | {g(build_q)} (build) + 0 per cell | {g(fa['aggregate_per_delivered_estimate'])}x per delivered estimate; {g(fa['aggregate_repetition_matched'])}x repetition-matched |",
          f"| Time at {SHOT} s per query | {g(q_alone * SHOT)} s | {g(build_q * SHOT)} s | as queries |",
          f"| Energy (cyan1.Meter) | {g(alone['energy'])} J | {g(build['energy'])} J | as queries |",
          f"| Money (cyan1.Meter) | ${g(alone['money'])} | ${g(build['money'])} | as queries |",
          "",
          f"- Per cell: 0 queries against IQAE's {g(res['queries']['iqae_alone_per_cell_mean'])} queries per estimate: unbounded, both sides named. Reading all {n:,} cells took {g(read_s)} s of measured compute.",
          f"- Two aggregates, both measured: per delivered estimate (row 8's Q: one IQAE run per cell) {g(fa['aggregate_per_delivered_estimate'])}x, counting the build's 64 estimates per amplitude; repetition-matched (64 estimates per cell on both sides, as the RMSE is measured) {g(fa['aggregate_repetition_matched'])}x.",
          f"- Cost law (VISION_MISSION.md#L125, O25), c_read = 0 queries: r = 1 - 192/(6N) = {res['cost_law_O25']['r']:.9f}, factor 1/(1-r) = {g(res['cost_law_O25']['factor_at_r'])}x; the N at which 10^6 is reached: {res['cost_law_O25']['N_for_1e6']:,}. This counts held amplitudes, not their 64 repetitions; the repetition-matched factor above is its measured form. For time, c_read/c_full = {g(res['cost_law_O25']['time_c_read_over_c_full'])} (measured read seconds per cell against IQAE's queries x shot time).",
          "- Structure, stated in the seal before the run: RMSE^2 of a cell is the weighted mean of its six held amplitudes' own mean-square errors (exact), so a cell can exceed eps only if a held amplitude's own RMSE does; the N cells read that structure.",
          "- Scope: weighted sums over the 32 recorded laws' 6-vectors, classical simulation of the quantum host, time = queries x shot time; real-traffic N or r not measured. No register entry without the owner's word."]
    md = "\n".join(L_) + "\n"
    for ext in ("md", "txt"):
        open(os.path.join(HERE, f"RESULTS_ROW08I.{ext}"), "w", encoding="utf-8", newline="\n").write(md)
    letter = ["address: 8 / row8 one structure many representations / * / * / sealed / result", "form: text/plain", "format: seed-letter/0.1",
              f"genesis: {GENESIS}", "hash: sha256", f"time: {started}", "",
              f"ROW08I sealed result (seal {commit}, run started {started}).",
              f"{n:,} cells of row 8's host assembled from 192 held IQAE amplitudes at 0 queries per cell; cells over eps {fails:,}, maximum weighted RMSE {g(mx)}. Level: {level}.",
              f"Queries: IQAE alone {g(q_alone)} against the held build {g(build_q)}: {g(fa['aggregate_per_delivered_estimate'])}x per delivered estimate, {g(fa['aggregate_repetition_matched'])}x repetition-matched; cost law at r = 1 - 192/(6N): {g(res['cost_law_O25']['factor_at_r'])}x.",
              "Files: experiments/row08i/RESULTS_ROW08I.md, RESULTS_row08i.json."]
    text = "\n".join(l.rstrip() for l in letter) + "\n"
    open(os.path.join(HERE, "LETTER_ROW08I.txt"), "w", encoding="utf-8", newline="\n").write(text)
    lid = "sha256:" + hashlib.sha256(text.encode()).hexdigest()
    v10 = open(os.path.join(ROOT, "experiments", "row08k", "LETTER_SET_L1_v10.txt"), encoding="utf-8").read().splitlines()
    open(os.path.join(HERE, "LETTER_SET_L1_v11.txt"), "w", encoding="utf-8", newline="\n").write(
        "\n".join(v10 + [f"{lid} experiments/row08i/LETTER_ROW08I.txt"]) + "\n")
    print(json.dumps({k: res[k] for k in ("level", "cells_read", "fails", "max_rmse", "mean_rmse", "held_amplitude_rmse", "queries",
                                          "factor", "time_s", "cost_law_O25")}))
    print("letter", lid)


if __name__ == "__main__":
    md = sys.argv[1]
    if md == "time":
        mode_time(int(sys.argv[2]), sys.argv[3])
    elif md == "cells":
        mode_cells(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    else:
        mode_score(sys.argv[2], sys.argv[3])
