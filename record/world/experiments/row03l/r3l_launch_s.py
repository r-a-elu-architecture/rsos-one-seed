"""ROW3-UTSA launcher (new, 2 Dec): one process per series (r3l_land_s.py); run through r3l_run4.py, at most 4 at once;
wall = from the first start to the last end, measured. Then the bench read from the row logs.
Fields: series, crashed, uses, parity_checked, parity_equal, parity_last_equal_all, letters_byte_exact, escapes,
escapes_mismatch, check_end_equal_all, per_use_cyan{bits, time, energy, money}, per_use_blue_b_bits,
last_use[]{series, n, grid_s, cyan_per_use_s, cyan_last_step_s, factor_grid, factor_grid_last_step, equal_to_grid,
grid_config, held_bic, scores}, pelt_at_steps{median_factor, min_factor, max_factor, n}, grid_equal (count),
cells_ge_1e6_last_step, factor_grid_last_step_median, cells_ge_1e6_mean, factor_grid_median, wall_s, processes.
The time factor is read from factor_grid_last_step (the same decision on both sides); the mean per use is beside it.
  python r3l_run4.py r3l_launch_s dev|run <tag>"""
import json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r3l_land_s as LS
W, TARIFF = LS.L.W_LOCAL, LS.L.TARIFF

def main():
    mode, tag = sys.argv[1], sys.argv[2]
    dev, fresh = LS.R.split(LS.R.load()); names = [r["name"] for r in (dev if mode == "dev" else fresh)]
    t0 = time.time()
    P = [subprocess.Popen([sys.executable, os.path.join(HERE, "r3l_land_s.py"), mode, nm, tag]) for nm in names]
    rc = [p.wait() for p in P]; wall = time.time() - t0
    crashed = [nm for nm, c in zip(names, rc) if c != 0]; res = []
    for nm in names:
        p = os.path.join(HERE, "rowlogs", f"{tag}_{nm}.json")
        if nm not in crashed and os.path.isfile(p): res.append(json.load(open(p)))
    U = sum(x["n"] for x in res); tc = sum(x["time_s"]["cyan"] for x in res) / U
    last = [{"series": x["series"], "n": x["n"], "grid_s": x["time_s"]["blue_a_one_use_at_n"], "cyan_per_use_s": x["time_s"]["cyan"] / x["n"],
             "cyan_last_step_s": x["time_s"]["cyan_last_step"], "factor_grid": x["time_s"]["blue_a_one_use_at_n"] / (x["time_s"]["cyan"] / x["n"]),
             "factor_grid_last_step": x["time_s"]["blue_a_one_use_at_n"] / x["time_s"]["cyan_last_step"],
             "equal_to_grid": x["equal_to_grid"], "grid_config": x["grid_config"], "held_bic": x["held_bic"], "scores": x["scores"]} for x in res]
    fp = [x["time_s"]["blue_b_at_steps"][t] / x["time_s"]["cyan_at_steps"][t] for x in res for t in x["time_s"]["blue_b_at_steps"]]
    fg = [z["factor_grid"] for z in last]; fl = [z["factor_grid_last_step"] for z in last]
    out = {"row": "3", "host": "UTSA", "mode": mode, "tag": tag, "series": len(res), "crashed": crashed, "uses": U,
           "parity_checked": sum(len(x["parity_steps"]) for x in res), "parity_equal": sum(x["parity_equal"] for x in res),
           "parity_last_equal_all": bool(res) and not crashed and all(x["parity_last_equal"] for x in res),
           "letters_byte_exact": sum(x["letters_byte_exact"] for x in res), "escapes": sum(x["escapes"] for x in res),
           "escapes_mismatch": sum(x["escapes_mismatch"] for x in res), "check_end_equal_all": all(x["check_end_equal"] for x in res),
           "per_use_cyan": {"bits": sum(x["bits_cyan"] for x in res) / U, "time": tc, "energy": tc * W, "money": tc * W / 3.6e6 * TARIFF},
           "per_use_blue_b_bits": sum(x["bits_blue_b"] for x in res) / U, "last_use": last,
           "pelt_at_steps": {"median_factor": float(np.median(fp)), "min_factor": float(min(fp)), "max_factor": float(max(fp)), "n": len(fp)} if fp else None,
           "grid_equal": sum(z["equal_to_grid"] for z in last),
           "cells_ge_1e6_last_step": sum(f >= 1e6 for f in fl), "factor_grid_last_step_median": float(np.median(fl)) if fl else None,
           "cells_ge_1e6_mean": sum(f >= 1e6 for f in fg), "factor_grid_median": float(np.median(fg)) if fg else None,
           "wall_s": round(wall, 1), "processes": len(names)}
    json.dump(out, open(os.path.join(HERE, f"RESULTS_R3L_{tag}.json"), "w", newline="\n"), indent=1)
    print(f"row 3 UTSA {mode}: series {len(res)} crashed {crashed} uses {U} parity {out['parity_equal']}/{out['parity_checked']} "
          f"last all {out['parity_last_equal_all']} exact {out['letters_byte_exact']}/{U} check {out['check_end_equal_all']} "
          f"grid-equal {out['grid_equal']}/{len(last)} last-step factor median {out['factor_grid_last_step_median']:.3g}x "
          f"cells>=1e6 {out['cells_ge_1e6_last_step']}/{len(fl)} (mean per use: median {out['factor_grid_median']:.3g}x, "
          f"{out['cells_ge_1e6_mean']}/{len(fg)}) wall {out['wall_s']} s")

if __name__ == "__main__":
    main()
