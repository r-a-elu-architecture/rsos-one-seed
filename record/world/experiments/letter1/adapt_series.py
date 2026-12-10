"""Series host adapter (row 3, C-009): each published value of a series is a letter in a Library (book = the series, place =
its step, writer = the authors, bytes = the float64 load() reads). The receiver's rebuilt value lands only through LAND's
land_exact: if it is not byte-identical to the letter, the letter itself is sent and lands. The code of r3l_land.py (letters,
places, b8, Receiver) and s1_pelt's HeldPELT and gamma code run unchanged; no batch PELT and no grid run here.
  python adapt_series.py <series name> <out json>"""
import hashlib, json, math, os, sys
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "experiments", "row03l")]
from rsoslang.core.letter import Library, land_exact
import r3l_land as L
S, R = L.S, L.R


def land_series(r):
    y, n, fl = r["y"], r["n"], r["floor"]; name = r["name"]; pen = 3 * math.log(n)
    raw = L.letters(name); mu, sd = raw.mean(), (raw.std() or 1.0); d = max(L.places(v) for v in raw)
    lib = Library()
    for t in range(1, n + 1): lib.write(name, t, L.b8(y[t - 1]), writer="authors", time=t)
    rx = L.Receiver(d, mu, sd); H = S.HeldPELT("meanvar", pen, fl); ref = hashlib.sha256()
    bits = 64.0; esc = esc_mis = exact = 0
    for t in range(1, n + 1):
        letter = lib.at(name, t); x = float(raw[t - 1]); ref.update(letter.value)
        N = int(Decimal(repr(x)).scaleb(d)) if L.places(x) <= d else None
        if N is not None and rx.N is not None:
            k = N - rx.N; trial = float((np.float64(rx.letter(N)) - mu) / sd)
            if not land_exact(L.b8(trial), letter)[1]: msg = ("x", x); esc_mis += 1
            elif S.gamma_bits(k) <= 64: msg = ("k", k)
            else: msg = ("x", x)
        else: msg = ("x", x)
        if msg[0] == "x" and not land_exact(L.b8((np.float64(x) - mu) / sd), letter)[1]: msg = ("z", float(y[t - 1]))
        bits += 1 + (S.gamma_bits(msg[1]) if msg[0] == "k" else 64); esc += msg[0] != "k"
        landed = rx.land(msg); H.push(landed); H.cps(); H.digest()
        exact += land_exact(L.b8(landed), letter)[1]
    bits += 64
    return {"series": name, "n": n, "cps_final": H.cps(), "letters_byte_exact": exact, "escapes": esc,
            "escapes_mismatch": esc_mis, "check_end_equal": H.h.digest() == ref.digest(), "bits_cyan": bits}


def main():
    name, outp = sys.argv[1], sys.argv[2]
    dev, fresh = R.split(R.load()); r = {x["name"]: x for x in dev + fresh}[name]
    out = land_series(r); json.dump(out, open(outp, "w", newline="\n"), indent=1)
    print(name, out["n"], out["letters_byte_exact"], len(out["cps_final"]))

if __name__ == "__main__":
    main()
