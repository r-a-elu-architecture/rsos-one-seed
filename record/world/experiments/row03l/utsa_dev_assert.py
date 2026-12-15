"""Development assert (dev split only): the grid loop copied into r3l_land_s.py returns the same change points as the pinned
s1_pelt.grid_once on the same series, and every field r3l_land_s.py and r3l_launch_s.py name is written.
Fields: series, grid_once_cps_equal, grid_once_s, rowlog_fields_missing[], results_fields_missing[], ok.
  python utsa_dev_assert.py <dev series> <tag>"""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r3l_land_s as LS
S, R = LS.S, LS.R
ROW = ["series", "n", "d", "parity_steps", "parity_equal", "parity_last_equal", "first_diff", "letters_byte_exact", "escapes",
       "escapes_mismatch", "check_end_equal", "bits_cyan", "bits_blue_b", "time_s", "cps_final", "grid_final_cps", "grid_config",
       "held_bic", "equal_to_grid", "scores"]
TIME = ["cyan", "cyan_last_step", "blue_b_at_steps", "cyan_at_steps", "blue_a_one_use_at_n"]
CFG = ["cost", "kind", "value", "pen", "bic"]
RES = ["series", "crashed", "uses", "parity_checked", "parity_equal", "parity_last_equal_all", "letters_byte_exact", "escapes",
       "escapes_mismatch", "check_end_equal_all", "per_use_cyan", "per_use_blue_b_bits", "last_use", "pelt_at_steps", "grid_equal",
       "cells_ge_1e6_last_step", "factor_grid_last_step_median", "cells_ge_1e6_mean", "factor_grid_median", "wall_s", "processes"]
LAST = ["series", "n", "grid_s", "cyan_per_use_s", "cyan_last_step_s", "factor_grid", "factor_grid_last_step", "equal_to_grid",
        "grid_config", "held_bic", "scores"]

def main():
    name, tag = sys.argv[1], sys.argv[2]
    dev, _ = R.split(R.load()); r = {x["name"]: x for x in dev}[name]
    row = json.load(open(os.path.join(HERE, "rowlogs", f"{tag}_{name}.json"))); res = json.load(open(os.path.join(HERE, f"RESULTS_R3L_{tag}.json")))
    t0 = time.perf_counter(); g = S.grid_once(r["y"], r["n"], r["floor"]); tg = time.perf_counter() - t0
    miss_row = [k for k in ROW if k not in row] + [f"time_s.{k}" for k in TIME if k not in row.get("time_s", {})] + \
               [f"grid_config.{k}" for k in CFG if k not in (row.get("grid_config") or {})]
    miss_res = [k for k in RES if k not in res] + [f"last_use.{k}" for k in LAST if res.get("last_use") and k not in res["last_use"][0]]
    out = {"series": name, "grid_once_cps_equal": g == row["grid_final_cps"], "grid_once_s": tg,
           "rowlog_fields_missing": miss_row, "results_fields_missing": miss_res}
    out["ok"] = out["grid_once_cps_equal"] and not miss_row and not miss_res
    json.dump(out, open(os.path.join(HERE, "devprobe", f"DEV_UTSA_ASSERT_{tag}.json"), "w", newline="\n"), indent=1); print(json.dumps(out))

if __name__ == "__main__":
    main()
