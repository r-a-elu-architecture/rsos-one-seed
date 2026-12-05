"""ROW3-LETTER launcher: one process per series, all at once (wall = the slowest single series, measured); then the
whole bench read from the row logs. Fields: series, uses, steps_equal, parity_every_step, letters_byte_exact, escapes,
check_end_equal (all series), per_use{cyan, blue_b, blue_a_one_use_at_n}{bits, time, energy, money}, factors, wall_s.
  python r3l_launch.py dev|run <tag>"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r3l_land as L
W, TARIFF = L.W_LOCAL, L.TARIFF

def main():
    mode, tag = sys.argv[1], sys.argv[2]
    dev, fresh = L.R.split(L.R.load()); names = [r["name"] for r in (dev if mode == "dev" else fresh)]
    t0 = time.time()
    P = [subprocess.Popen([sys.executable, os.path.join(HERE, "r3l_land.py"), mode, nm, tag]) for nm in names]
    rc = [p.wait() for p in P]; wall = time.time() - t0
    res = []; crashed = [nm for nm, c in zip(names, rc) if c != 0]
    for nm in names:
        p = os.path.join(HERE, "rowlogs", f"{tag}_{nm}.json")
        if nm not in crashed and os.path.isfile(p): res.append(json.load(open(p)))
    U = sum(x["n"] for x in res)
    pu = {"cyan": {"bits": sum(x["bits_cyan"] for x in res) / U, "time": sum(x["time_s"]["cyan"] for x in res) / U},
          "blue_b": {"bits": sum(x["bits_blue_b"] for x in res) / U, "time": sum(x["time_s"]["blue_b"] for x in res) / U}}
    lib = {"cyan": sum(x["bits_library_cyan"] for x in res) / U, "blue_b": sum(x["bits_library_blue_b"] for x in res) / U}
    for a in pu: pu[a]["energy"] = pu[a]["time"] * W; pu[a]["money"] = pu[a]["energy"] / 3.6e6 * TARIFF
    last = [{"series": x["series"], "n": x["n"], "grid_s": x["time_s"]["blue_a_one_use_at_n"],
             "cyan_per_use_s": x["time_s"]["cyan"] / x["n"], "factor_time": x["time_s"]["blue_a_one_use_at_n"] / (x["time_s"]["cyan"] / x["n"]),
             "bits_cyan_per_use": x["bits_cyan"] / x["n"], "bits_blue_b_per_use": x["bits_blue_b"] / x["n"]} for x in res]
    out = {"row": "3", "mode": mode, "tag": tag, "series": len(res), "crashed": crashed, "uses": U,
           "steps_equal": sum(x["steps_equal"] for x in res), "parity_every_step": bool(res) and not crashed and all(x["steps_equal"] == x["n"] for x in res),
           "letters_byte_exact": sum(x["letters_byte_exact"] for x in res), "escapes": sum(x["escapes"] for x in res),
           "escapes_mismatch": sum(x["escapes_mismatch"] for x in res), "check_end_equal_all": all(x["check_end_equal"] for x in res),
           "per_use": pu, "factor_vs_blue_b": {m: pu["blue_b"][m] / pu["cyan"][m] for m in ("bits", "time", "energy", "money")},
           "bits_library_per_use": lib, "bits_library_factor_parity": lib["blue_b"] / lib["cyan"],
           "blue_a_last_use": last, "wall_s": round(wall, 1), "processes": len(names)}
    json.dump(out, open(os.path.join(HERE, f"RESULTS_R3L_{tag}.json"), "w", newline="\n"), indent=1)
    f = out["factor_vs_blue_b"]; mx = max(last, key=lambda z: z["factor_time"]) if last else None
    print(f"row 3 {mode}: series {len(res)} crashed {crashed} uses {U} parity {out['parity_every_step']} ({out['steps_equal']}/{U}) "
          f"exact {out['letters_byte_exact']}/{U} esc {out['escapes']} check {out['check_end_equal_all']} wall {out['wall_s']} s; "
          f"vs blue(b) bits {f['bits']:.4f}x time {f['time']:.1f}x; vs grid at last use max {mx['factor_time']:.3g}x ({mx['series']}, n {mx['n']})")

if __name__ == "__main__":
    main()
