"""ROW3-LETTER (row 3): each new point of a TCPD series lands on the receiver's held exact PELT state as its original
letter, byte-exact (U160), never a rebuilt value. SOUP1's one unequal step (children_per_woman, step 270) came from
values rebuilt in floating point as last + k quanta (RESULTS_SOUP1.md, "Row 3's one unequal step, its address").
  Held once (not rebuilt): HeldPELT of experiments/soup1/s1_pelt.py and pelt(), split(), load() of
  experiments/cyan1/rows/row03_tcpd.py, imported unchanged.
  The letter   the published value of the point, as float64 (the bytes both PELTs read). Its alphabet is read from the
               series' own letters: d = the most decimal places of any letter's shortest form (repr), so each letter
               is an integer N in units of 10^-d. Both receivers hold d and the z constants (mean, spread of the
               series, as load() computes them), as in SOUP1.
  Each use     the sender sends k = N_t - N_(t-1) (flag bit + Elias gamma of the zigzag of k), or an escape (flag bit +
               the letter's 64 bits) when the gamma code is longer or when the letter rebuilt from N is not
               byte-identical to the original; the receiver rebuilds the letter from N by exact decimal arithmetic and
               lands z = (letter - mean) / spread. Every landed z is compared byte for byte with load()'s z.
  Cyan         + 64 bits of the held digest at the start and one 64-bit check at the end of the stream (SOUP1's form).
  Blue (b)     the same code without the digest (owner's fix 1 in SEAL_SOUP1 section 3: its receiver holds the last
               value too); one batch PELT on the original prefix per use (the parity reference).
  Blue (a)     the grid of row03_tcpd.py (210 PELT runs + BIC selection, TCPDBench's search) at one use: the last.
Meters per use: bits; time; energy = time x 65 W; money = energy x 0.20 USD/kWh (local; tokens and calls 0).
Fields: per series: series, n, d, steps_equal, first_diff, letters_byte_exact, escapes, escapes_mismatch, check_end_equal,
bits_cyan, bits_blue_b, bits_library_cyan, bits_library_blue_b, time_s{cyan, blue_b, blue_a_one_use_at_n}, cps_final, grid_final_cps.
  python r3l_land.py dev|run <series name> <tag>"""
import hashlib, json, math, os, struct, sys, time
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); EX = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EX, "soup1"))
import s1_pelt as S                                   # HeldPELT, grid_once, gamma_bits (held once)
R = S.R
R.DATA = os.environ.get("R3L_DATA", R.DATA)           # the untracked TCPD build; checked against TCPD_MANIFEST.json
W_LOCAL, TARIFF = 65.0, 0.20
LIB_ADDR = 6        # library held (owner, 2 Dec): the series' address in TCPD's 42 series, ceil(log2 42) bits, once per stream;
                    # then 1 bit per use (the event: the next letter, its step given by order); the library's identity is
                    # its sha256 in TCPD_MANIFEST.json, held (0 bits). The field's form is given the same library and form.
b8 =lambda x: struct.pack("<d", float(x))

def places(x):
    e = Decimal(repr(float(x))).as_tuple().exponent
    return -e if e < 0 else 0

def letters(name):
    """The series' published values, missing values carried forward exactly as load() does."""
    raw = json.load(open(os.path.join(R.DATA, name + ".json")))["series"][0]["raw"]
    y = np.array([np.nan if v is None else v for v in raw], float)
    for i in range(len(y)):
        if np.isnan(y[i]): y[i] = y[i - 1] if i else np.nanmean(y)
    return y

class Receiver:
    """Holds d, the z constants and N of the last letter; lands one message as a z value."""
    def __init__(s, d, mu, sd): s.d, s.mu, s.sd, s.N = d, mu, sd, 0
    def letter(s, N): return float(Decimal(N).scaleb(-s.d))
    def land(s, msg):
        kind, v = msg
        if kind == "z": s.N = None; return v                                     # the landed z itself (64 bits)
        if kind == "k": s.N += v; x = s.letter(s.N)
        else: x = v; s.N = int(Decimal(repr(x)).scaleb(s.d)) if places(x) <= s.d else None
        return float((np.float64(x) - s.mu) / s.sd)

def series_run(r):
    y, n, fl = r["y"], r["n"], r["floor"]; pen = 3 * math.log(n)
    raw = letters(r["name"]); mu, sd = raw.mean(), (raw.std() or 1.0); d = max(places(v) for v in raw)
    rx = Receiver(d, mu, sd); H = S.HeldPELT("meanvar", pen, fl); ref = hashlib.sha256()
    bits = 64.0; bits_b = 0.0; esc = esc_mis = exact = equal = 0; first_diff = None; tc = tb = 0.0
    for t in range(1, n + 1):
        x = float(raw[t - 1]); ref.update(b8(y[t - 1]))
        N = int(Decimal(repr(x)).scaleb(d)) if places(x) <= d else None
        if N is not None and rx.N is not None:
            k = N - rx.N; trial = float((np.float64(rx.letter(N)) - mu) / sd)
            if b8(trial) != b8(y[t - 1]): msg = ("x", x); esc_mis += 1
            elif S.gamma_bits(k) <= 64: msg = ("k", k)
            else: msg = ("x", x)
        else: msg = ("x", x)
        if msg[0] == "x" and b8((np.float64(x) - mu) / sd) != b8(y[t - 1]): msg = ("z", float(y[t - 1]))
        c = 1 +(S.gamma_bits(msg[1]) if msg[0] == "k" else 64); bits += c; bits_b += c; esc += msg[0] != "k"
        t0 = time.perf_counter(); land = rx.land(msg); H.push(land); cp = H.cps(); dg = H.digest(); tc += time.perf_counter() - t0
        exact += b8(land) == b8(y[t - 1])
        t0 = time.perf_counter(); b = R.pelt(y[:t], "meanvar", pen, fl); tb += time.perf_counter() - t0
        if cp == b: equal += 1
        elif first_diff is None: first_diff = t
    bits += 64; chk = H.h.digest() == ref.digest()                                # one check at the end of the stream
    t0 = time.perf_counter(); g = S.grid_once(y, n, fl); tg = time.perf_counter() - t0
    return {"series": r["name"], "n": n, "d": d, "steps_equal": equal, "first_diff": first_diff, "letters_byte_exact": exact,
            "escapes": esc, "escapes_mismatch": esc_mis, "check_end_equal": chk, "bits_cyan": bits, "bits_blue_b": bits_b,
            "bits_library_cyan": LIB_ADDR + n, "bits_library_blue_b": LIB_ADDR + n, "time_s": {"cyan": tc, "blue_b": tb, "blue_a_one_use_at_n": tg}, "cps_final": H.cps(), "grid_final_cps": g}

def main():
    mode, name, tag = sys.argv[1], sys.argv[2], sys.argv[3]
    dev, fresh = R.split(R.load()); r = {x["name"]: x for x in (dev if mode == "dev" else fresh)}[name]
    out = series_run(r); os.makedirs(os.path.join(HERE, "rowlogs"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "rowlogs", f"{tag}_{name}.json"), "w", newline="\n"), indent=1)
    print(f"{name}: n {out['n']} equal {out['steps_equal']} exact {out['letters_byte_exact']} esc {out['escapes']} check {out['check_end_equal']}")

if __name__ == "__main__":
    main()
