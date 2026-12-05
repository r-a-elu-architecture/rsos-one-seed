"""ROW3-UTSA (new, 2 Dec): r3l_land.py's landing on long series, with parity read at the decisions that carry the claim.
Imported unchanged from r3l_land.py: letters, places, b8, Receiver, the HeldPELT and grid of s1_pelt.py, row03_tcpd.
  Every step   the letter lands (the same code as r3l_land.series_run) and is compared byte for byte with load()'s z;
               cyan's time is measured at every step.
  Parity       the batch PELT on the original prefix (the host's judge) at the steps of parity_steps(): the last use of
               the series plus 50 earlier prefixes drawn by a fixed seed from 1 .. n - 1, listed before the run
               (UTSA_PARITY_STEPS.json). Every-step parity on TCPD is already measured (RESULTS_ROW03_LETTER.md).
  Grid         one use, the last (the largest prefix): s1_pelt.grid_once's loop line for line (GRID, named_pen, pelt,
               bic_meanvar of row03_tcpd), keeping the chosen configuration and its BIC as well as its change points.
  Last use     the held change points against the grid's BIC-selected change points; where they differ, both scored
               against the authors' labels with row03_tcpd.score (TCPDBench F1, margin 5, and covering).
Fields: series, n, d, parity_steps, parity_equal, parity_last_equal, first_diff, letters_byte_exact, escapes,
escapes_mismatch, check_end_equal, bits_cyan, bits_blue_b, time_s{cyan, cyan_last_step, blue_b_at_steps{t: s},
cyan_at_steps{t: s}, blue_a_one_use_at_n}, cps_final, grid_final_cps, grid_config{cost, kind, value, pen, bic}, held_bic,
equal_to_grid, scores{held: [f1, cover], grid: [f1, cover]} (only where not equal).
  python r3l_land_s.py dev|run <series name> <tag>"""
import hashlib, json, math, os, sys, time
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r3l_land as L
S, R = L.S, L.R
SEED, K = 20261202, 50

def parity_steps(name, n):
    rng = np.random.default_rng([SEED, int(hashlib.md5(name.encode()).hexdigest()[:8], 16)])
    return sorted(int(t) for t in rng.choice(np.arange(1, n), K, replace=False)) + [n]

def series_run(r):
    y, n, fl = r["y"], r["n"], r["floor"]; pen = 3 * math.log(n); P = set(parity_steps(r["name"], n))
    raw = L.letters(r["name"]); mu, sd = raw.mean(), (raw.std() or 1.0); d = max(L.places(v) for v in raw)
    rx = L.Receiver(d, mu, sd); H = S.HeldPELT("meanvar", pen, fl); ref = hashlib.sha256()
    bits = 64.0; bits_b = 0.0; esc = esc_mis = exact = 0; tc = 0.0; tb = {}; tcs = {}; eq = {}; last_step = 0.0
    for t in range(1, n + 1):                                                    # the landing: as r3l_land.series_run
        x = float(raw[t - 1]); ref.update(L.b8(y[t - 1]))
        N = int(Decimal(repr(x)).scaleb(d)) if L.places(x) <= d else None
        if N is not None and rx.N is not None:
            k = N - rx.N; trial = float((np.float64(rx.letter(N)) - mu) / sd)
            if L.b8(trial) != L.b8(y[t - 1]): msg = ("x", x); esc_mis += 1
            elif S.gamma_bits(k) <= 64: msg = ("k", k)
            else: msg = ("x", x)
        else: msg = ("x", x)
        if msg[0] == "x" and L.b8((np.float64(x) - mu) / sd) != L.b8(y[t - 1]): msg = ("z", float(y[t - 1]))
        c = 1 + (S.gamma_bits(msg[1]) if msg[0] == "k" else 64); bits += c; bits_b += c; esc += msg[0] != "k"
        t0 = time.perf_counter(); land = rx.land(msg); H.push(land); cp = H.cps(); H.digest(); dt = time.perf_counter() - t0
        tc += dt; last_step = dt; exact += L.b8(land) == L.b8(y[t - 1])
        if t in P:
            t0 = time.perf_counter(); b = R.pelt(y[:t], "meanvar", pen, fl); tb[t] = time.perf_counter() - t0
            tcs[t] = dt; eq[t] = cp == b
    bits += 64; chk = H.h.digest() == ref.digest()
    t0 = time.perf_counter(); runs = []                                         # s1_pelt.grid_once, keeping the configuration
    for cost, (kind, v) in R.GRID:
        gp = R.named_pen(v, n, cost) if kind == "named" else v
        cps = R.pelt(y, cost, gp, fl); runs.append((R.bic_meanvar(y, cps, fl), cps, cost, kind, v, gp))
    gb, g, gc, gk, gv, gpen = min(runs, key=lambda x: x[0]); tg = time.perf_counter() - t0
    held = H.cps(); same = held == g
    sc = None if same else {"held": list(R.score(r, held)), "grid": list(R.score(r, g))}
    bad = [t for t in sorted(eq) if not eq[t]]
    return {"series": r["name"], "n": n, "d": d, "parity_steps": sorted(P), "parity_equal": sum(eq.values()),
            "parity_last_equal": eq[n], "first_diff": bad[0] if bad else None, "letters_byte_exact": exact, "escapes": esc,
            "escapes_mismatch": esc_mis, "check_end_equal": chk, "bits_cyan": bits, "bits_blue_b": bits_b,
            "time_s": {"cyan": tc, "cyan_last_step": last_step, "blue_b_at_steps": tb, "cyan_at_steps": tcs, "blue_a_one_use_at_n": tg},
            "cps_final": held, "grid_final_cps": g, "grid_config": {"cost": gc, "kind": gk, "value": gv, "pen": gpen, "bic": gb},
            "held_bic": R.bic_meanvar(y, held, fl), "equal_to_grid": same, "scores": sc}

def main():
    mode, name, tag = sys.argv[1], sys.argv[2], sys.argv[3]
    dev, fresh = R.split(R.load()); r = {x["name"]: x for x in (dev if mode == "dev" else fresh)}[name]
    out = series_run(r); os.makedirs(os.path.join(HERE, "rowlogs"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "rowlogs", f"{tag}_{name}.json"), "w", newline="\n"), indent=1)
    print(f"{name}: n {out['n']} parity {out['parity_equal']}/{len(out['parity_steps'])} last {out['parity_last_equal']} grid-equal {out['equal_to_grid']} exact {out['letters_byte_exact']} check {out['check_end_equal']}")

if __name__ == "__main__":
    main()
