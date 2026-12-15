"""HELD-CHANGE (owner 00:08 29 Nov: test it here with RSOS, apply what our project needs).
Lesson 88 applied: hold what blue's standard form cannot. Both ends hold the ledger host (293 tiers, the 2025 record in
RSOS form: REPLAY-L's snapshot and grammar); the sender changes it by k of the owner's operators (REPLAY-OP's 12).
- CYAN (the centre): the sender sends the operators themselves (op, tier, argument: a few bytes each) and a 64-bit
  digest of the new state; the receiver applies them to its held snapshot and runs the host's own grammar (relay,
  advance, holds, carry), which unfolds every downstream change; parity = its digest matches.
- BLUE (strongest standard for sending a change between two holders of the same document): the smallest of
  lzma / bz2 / zlib over a zero-context line delta of the canonical state (one line per tier: the changed tiers' index
  and new line), plus the same 64-bit digest; the receiver patches its held state.
Meters: bits sent; time sender + receiver; energy = time x 65 W; money = kWh x 0.20 USD; tokens = bytes / 4 of the
message as text (computed, as a model channel would carry it). Host: seen (the ledger); cells: fresh draws.
  python3 -I held_change.py <path to experiments-cue/universe121> [--n 50] [--base 81000]"""
import hashlib, json, lzma, bz2, zlib, os, random, sys, time, argparse
ap = argparse.ArgumentParser(); ap.add_argument("ec"); ap.add_argument("--n", type=int, default=50); ap.add_argument("--base", type=int, default=81000)
ap.add_argument("--ks", default="1,4,16,64"); a = ap.parse_args()
sys.path.insert(0, a.ec); _argv = sys.argv; sys.argv = [sys.argv[0]]
import replay_ops as R  # noqa: E402
sys.argv = _argv
OPS = list(R.OPS); WORDS = R.WORDS; GLY = R.GLY
canon = lambda rec: [json.dumps(t, sort_keys=True, default=list, separators=(",", ":")) for t in rec]
dig = lambda lines: hashlib.sha256("\n".join(lines).encode()).digest()[:8]
BASE_LINES = canon(R.BOOK)

def apply_many(hs):
    """Compose k operators on the held snapshot (each on the state left by the previous)."""
    S0 = [dict(s) for s in R.S0]; saved = R.S0
    try:
        for h in hs:
            R.S0 = S0; st = R.apply(h); S0 = st["tiers"]
        return {"tiers": S0, "mode": R.SNAP["mode"]}
    finally:
        R.S0 = saved

def enc(hs):
    """The operators as bytes: op (1 byte), tier (2), argument (2: a tier, a word index, a glyph index, a channel)."""
    out = bytearray()
    for h in hs:
        op = OPS.index(h[0]); arg = h[2] if len(h) > 2 else 0
        if isinstance(arg, str):
            arg = (WORDS.index(arg) if arg in WORDS else GLY.index(arg) if arg in GLY else "AKV".index(arg))
        out += bytes([op]) + int(h[1]).to_bytes(2, "big") + int(arg).to_bytes(2, "big")
    return bytes(out)

def dec(b):
    hs = []
    for j in range(0, len(b), 5):
        op = OPS[b[j]]; i = int.from_bytes(b[j + 1:j + 3], "big"); arg = int.from_bytes(b[j + 3:j + 5], "big")
        if op in ("transplant", "contain", "overlay", "beam"): hs.append((op, i, arg))
        elif op in ("select", "enter"): hs.append((op, i, WORDS[arg]))
        elif op == "pierce": hs.append((op, i, GLY[arg]))
        elif op == "colour": hs.append((op, i, "AKV"[arg]))
        elif op == "rehost": hs.append((op, i, R.EPS[arg] if isinstance(R.EPS[0], str) and False else arg))
        else: hs.append((op, i))
    return hs

def blue_send(old, new):
    ch = [(i, new[i]) for i in range(len(new)) if i >= len(old) or old[i] != new[i]]
    raw = "\n".join("%d\t%s" % (i, l) for i, l in ch).encode()
    best = min((lzma.compress(raw, preset=9 | lzma.PRESET_EXTREME), "lzma"), (bz2.compress(raw, 9), "bz2"), (zlib.compress(raw, 9), "zlib"), key=lambda x: len(x[0]))
    return best, len(ch)

def blue_recv(old, msg, kind):
    raw = {"lzma": lzma.decompress, "bz2": bz2.decompress, "zlib": zlib.decompress}[kind](msg).decode()
    new = list(old)
    for ln in raw.split("\n") if raw else []:
        i, l = ln.split("\t", 1); new[int(i)] = l
    return new

cells = []
for k in [int(x) for x in a.ks.split(",")]:
    for c in range(a.n):
        rng = random.Random(a.base + 1000 * k + c); hs = []
        while len(hs) < k:
            d = R.draw(rng, rng.choice(OPS), (1, R.N - 2))
            h = d[0] if d else None
            if h and h[0] != "rehost": hs.append(tuple(h))          # rehost's argument is an epoch key: kept out of the codec here
        new_lines = canon(R.RL.run(apply_many(hs))); d_new = dig(new_lines)
        # CYAN
        t0 = time.perf_counter(); msg = enc(hs) + d_new; t1 = time.perf_counter()
        got = canon(R.RL.run(apply_many(dec(msg[:-8])))); ok_c = dig(got) == msg[-8:]; t2 = time.perf_counter()
        # BLUE
        t3 = time.perf_counter(); (bm, kind), nch = blue_send(BASE_LINES, new_lines); bmsg = bm + d_new; t4 = time.perf_counter()
        gb = blue_recv(BASE_LINES, bmsg[:-8], kind); ok_b = dig(gb) == bmsg[-8:]; t5 = time.perf_counter()
        # BLUE, fastest form (per meter the least work counts): changed tiers by line compare, raw lines, patched
        t6 = time.perf_counter(); ch = [(i, new_lines[i]) for i in range(len(new_lines)) if BASE_LINES[i] != new_lines[i]]
        raw = "\n".join("%d\t%s" % (i, l) for i, l in ch); t7 = time.perf_counter(); gf = list(BASE_LINES)
        for ln in raw.split("\n") if raw else []:
            i_, l_ = ln.split("\t", 1); gf[int(i_)] = l_
        ok_f = dig(gf) == d_new; t8 = time.perf_counter()
        ctext = " ".join("%s %s %s" % (h[0], h[1], h[2] if len(h) > 2 else "") for h in hs)
        cells.append({"k": k, "blue_fast_s": (t7 - t6) + (t8 - t7), "blue_fast_ok": ok_f, "blue_fast_bytes": len(raw.encode()) + 8,
                      "cyan_text_bytes": len(ctext.encode()) + 16, "blue_text_bytes": len(raw.encode()) + 16, "seed": a.base + 1000 * k + c, "tiers_changed": nch, "cyan_ok": ok_c, "blue_ok": ok_b,
                      "cyan_bytes": len(msg), "blue_bytes": len(bmsg), "blue_codec": kind,
                      "cyan_s": (t1 - t0) + (t2 - t1), "blue_s": (t4 - t3) + (t5 - t4)})
W, TAR = 65.0, 0.20
res = {"host": "the 2025 ledger in RSOS form (293 tiers, REPLAY-L snapshot and grammar), seen", "state_bytes": len("\n".join(BASE_LINES)), "cells": cells}
os.makedirs("out", exist_ok=True); json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESULTS_HELD_CHANGE.json"), "w"), indent=1)
print("state bytes", res["state_bytes"])
for k in sorted({c["k"] for c in cells}):
    cs = [c for c in cells if c["k"] == k]; m = lambda f: sum(f(x) for x in cs) / len(cs)
    cb, bb = m(lambda x: x["cyan_bytes"]), m(lambda x: x["blue_bytes"]); cs_, bs_ = m(lambda x: x["cyan_s"]), m(lambda x: x["blue_s"])
    bt = m(lambda x: min(x["blue_s"], x["blue_fast_s"])); tc, tb = m(lambda x: x["cyan_text_bytes"]) / 4, m(lambda x: x["blue_text_bytes"]) / 4
    print("   per meter, blue's best: bits C/B %.2f | time C/B %.3f (blue fastest %.3f ms) | tokens (text/4) cyan %.1f blue %.1f C/B %.2f | blue fast exact %d/%d"
          % (bb / cb, bt / cs_, 1e3 * bt, tc, tb, tb / tc, sum(x["blue_fast_ok"] for x in cs), len(cs)))
    print("k=%d exact cyan %d/%d blue %d/%d | tiers changed %.1f | bytes cyan %.1f blue %.1f -> C/B bits %.2f | time ms cyan %.3f blue %.3f -> C/B time %.3f"
          % (k, sum(x["cyan_ok"] for x in cs), len(cs), sum(x["blue_ok"] for x in cs), len(cs), m(lambda x: x["tiers_changed"]), cb, bb, bb / cb, 1e3 * cs_, 1e3 * bs_, bs_ / cs_))
