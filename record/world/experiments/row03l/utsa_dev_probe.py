"""Development probe on UTSA development series (r3l_land's landing, unchanged, without the per-step parity reference):
cyan's cost per use and its held candidate set over a whole long series; the batch PELT on the prefix at a few steps;
one grid use at the last point. Units for the seal's predictions only; never on the run's series.
Fields: series, n, cyan_s_total, cyan_s_per_use, cyan_s_per_use_by_decile[10], candidates_max, candidates_final,
letters_byte_exact, escapes, pelt_prefix_s{t: s}, grid_s_at_n, cps_final_count, parity_at_sampled{t: bool}.
  python utsa_dev_probe.py <series name> <out json>"""
import json, math, os, struct, sys, time
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r3l_land as L
S, R = L.S, L.R

def main():
    name, outp = sys.argv[1], sys.argv[2]
    dev, _ = R.split(R.load()); r = {x["name"]: x for x in dev}[name]
    y, n, fl = r["y"], r["n"], r["floor"]; pen = 3 * math.log(n)
    raw = L.letters(name); mu, sd = raw.mean(), (raw.std() or 1.0); d = max(L.places(v) for v in raw)
    rx = L.Receiver(d, mu, sd); H = S.HeldPELT("meanvar", pen, fl); per = np.zeros(n); cmax = 0; exact = esc = 0
    samp = sorted({n // 10, n // 2, n}); cps_at = {}
    for t in range(1, n + 1):
        x = float(raw[t - 1]); N = int(Decimal(repr(x)).scaleb(d)) if L.places(x) <= d else None
        if N is not None and rx.N is not None and L.b8((np.float64(rx.letter(N)) - mu) / sd) == L.b8(y[t - 1]) and S.gamma_bits(N - rx.N) <= 64: msg = ("k", N - rx.N)
        elif L.b8((np.float64(x) - mu) / sd) == L.b8(y[t - 1]): msg = ("x", x)
        else: msg = ("z", float(y[t - 1]))
        esc += msg[0] != "k"
        t0 = time.perf_counter(); land = rx.land(msg); H.push(land); cp = H.cps(); H.digest(); per[t - 1] = time.perf_counter() - t0
        exact += L.b8(land) == L.b8(y[t - 1]); cmax = max(cmax, len(H.R))
        if t in samp: cps_at[t] = cp
    pp = {}; par = {}
    for t in samp:
        t0 = time.perf_counter(); b = R.pelt(y[:t], "meanvar", pen, fl); pp[t] = time.perf_counter() - t0; par[t] = b == cps_at[t]
    t0 = time.perf_counter(); S.grid_once(y, n, fl); tg = time.perf_counter() - t0
    out = {"series": name, "n": n, "cyan_s_total": float(per.sum()), "cyan_s_per_use": float(per.mean()),
           "cyan_s_per_use_by_decile": [float(c.mean()) for c in np.array_split(per, 10)], "candidates_max": int(cmax),
           "candidates_final": int(len(H.R)), "letters_byte_exact": int(exact), "escapes": int(esc), "pelt_prefix_s": pp,
           "grid_s_at_n": tg, "cps_final_count": len(H.cps()), "parity_at_sampled": par}
    json.dump(out, open(outp, "w", newline="\n"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "cyan_s_per_use_by_decile"}))

if __name__ == "__main__":
    main()
