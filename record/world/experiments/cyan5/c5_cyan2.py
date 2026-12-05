"""CYAN5: the CYAN2/3 rows through the sealed harness (experiments/cyan1/cyan1.py, rows/engine.py and each row's adapter,
all unchanged), switched by flags only:
  CYAN5_CAP  {"row": n}   the row's smallest complete cycle: its first n tasks; the row's sealed_n is set to n, so the
                          one-time WHITE is charged in full to the cells that run (gate 13)
  CYAN5_IDS  {"row": [..]} fresh task ids for a row whose adapter fixes them (row 5: cells 301, 302)
  CYAN5_ROW_TIMEOUT_S     each row's timeout (stall re-run, owner 22:2x): one process per row; a row still running at
                          its timeout is stopped with its process tree and recorded as stalled; the others finish
Each row writes its own log (rowlogs/{mode}_row{n}.log: time, row, phase, step). Everything else (fresh HotpotQA
offset, row 6 seeds, row 7 seed, row 8 cells, seen rows) is the harness's own flags.
Writes RESULTS_/OUTPUTS_/RAW_OUTPUTS_CYAN1_{mode}{tag}.json in experiments/cyan1, as the harness does.
  python c5_cyan2.py dev|run ROWS"""
import hashlib, json, multiprocessing as mp, os, pickle, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); C1 = os.path.join(HERE, "..", "cyan1"); LOGS = os.path.join(HERE, "rowlogs")
sys.path.insert(0, C1); os.chdir(C1)
import cyan1 as H
from rows import engine

_RUN, _ONE = engine.run, engine.one

def log(step):
    row, mode = os.environ.get("CYAN5_ROW"), os.environ.get("CYAN5_MODE")
    with open(os.path.join(LOGS, f"{mode}_row{row}.log"), "a", encoding="utf-8") as f: f.write(f"{time.strftime('%H:%M:%S')} row {row} phase {mode} step {step}\n")

def capped_run(host, mode):
    row = os.environ.get("CYAN5_ROW"); cap = json.loads(os.environ.get("CYAN5_CAP", "{}")).get(row)
    ids = json.loads(os.environ.get("CYAN5_IDS", "{}")).get(row); orig, white = host.tasks, host.white; done = [0]
    def tasks(m):
        t = orig(m)
        if ids and m != "dev": t = list(ids)
        if cap: t = t[:int(cap)]
        host.sealed_n = len(t); s.n = len(t); log(f"tasks {len(t)}"); return t
    def wh(m): log("white start"); r = white(m); log("white done"); return r
    def one(h, W, t):
        r = _ONE(h, W, t); done[0] += 1; log(f"task {done[0]}/{s.n} done"); return r
    class s: n = 0
    host.tasks, host.white = tasks, wh; engine.one = one
    r = _RUN(host, mode); log("engine done (parity, meters)"); return r

def row_proc(n, mode, out):
    os.environ["CYAN5_ROW"] = str(n); os.environ["CYAN5_MODE"] = mode; engine.run = capped_run; log("start")
    try: res = H.run_row((n, mode))
    except BaseException as e: res = {"row": n, "status": "crash", "error": f"{type(e).__name__}: {e}"}
    log(f"end status {res.get('status')}"); pickle.dump(res, open(out, "wb"))

def last_step(n, mode):
    p = os.path.join(LOGS, f"{mode}_row{n}.log")
    return open(p, encoding="utf-8").read().strip().splitlines()[-1] if os.path.isfile(p) else "no log"

def main():
    mode = sys.argv[1]; rows = [int(x) if x.isdigit() else x for x in sys.argv[2].split(",")]; T = float(os.environ.get("CYAN5_ROW_TIMEOUT_S", "300"))
    os.makedirs(LOGS, exist_ok=True); t0 = time.perf_counter(); procs = {}
    for n in rows:
        lp = os.path.join(LOGS, f"{mode}_row{n}.log")
        if os.path.isfile(lp): os.remove(lp)
        out = os.path.join(LOGS, f"{mode}_row{n}.pkl"); p = mp.Process(target=row_proc, args=(n, mode, out)); p.start(); procs[n] = (p, out, time.perf_counter())
    stalled = {}
    while any(p.is_alive() for p, _, _ in procs.values()):
        for n, (p, out, ts) in procs.items():
            if p.is_alive() and n not in stalled and time.perf_counter() - ts > T:
                stalled[n] = last_step(n, mode); subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
                print(f"row {n} stalled at its timeout {T:.0f} s; last step: {stalled[n]}", flush=True)
        time.sleep(2)
    res = []
    for n, (p, out, ts) in procs.items():
        if n in stalled: res.append({"row": n, "status": "stalled", "error": f"stalled: timeout {T:.0f} s; last step: {stalled[n]}"})
        elif os.path.isfile(out): res.append(pickle.load(open(out, "rb")))
        else: res.append({"row": n, "status": "crash", "error": f"no result (exit code {p.exitcode}); last step: {last_step(n, mode)}"})
    tag = os.environ.get("CYAN1_RESULTS_TAG", "")
    recs = []
    for r in res:
        if r["status"] == "ran": c = r["record"]; c["seconds"] = r["seconds"]; c["cells_counted"] = r["cells"]
        else: c = {"row": r["row"], "crash": int(r["status"] == "crash"), "stalled": int(r["status"] == "stalled"), "error": r.get("error", "")[:400],
                   "error_sha256": hashlib.sha256(r.get("error", "").encode()).hexdigest()}
        c["last_step"] = last_step(r["row"], mode); recs.append(c)
    out = {"mode": mode, "seconds_total": round(time.perf_counter() - t0, 2), "row_timeout_s": T, "stall_rerun": os.environ.get("CYAN5_STALL_RERUN", ""),
           "meters_settings": {"watts": H.WATTS, "tariff_usd_kwh": H.TARIFF, "j_per_token": H.J_TOK, "usd_per_token": H.USD_TOK},
           "cap": json.loads(os.environ.get("CYAN5_CAP", "{}")), "ids": json.loads(os.environ.get("CYAN5_IDS", "{}")), "rows": recs}
    json.dump(out, open(os.path.join(C1, f"RESULTS_CYAN1_{mode}{tag}.json"), "w", newline="\n"), indent=1, sort_keys=True)
    json.dump({str(r["row"]): r.get("outputs") for r in res}, open(os.path.join(C1, f"OUTPUTS_CYAN1_{mode}{tag}.json"), "w", newline="\n"), sort_keys=True, separators=(",", ":"))
    json.dump({str(r["row"]): r.get("raw_outputs") for r in res}, open(os.path.join(C1, f"RAW_OUTPUTS_CYAN1_{mode}{tag}.json"), "w", newline="\n"), sort_keys=True, separators=(",", ":"), default=str)
    for c in recs:
        print("row", c["row"], (f"parity {c['parity']} factor {json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in c['factor'].items()})} s {c.get('seconds')}"
                                if "factor" in c else c.get("error", "")[:200]), "|", c["last_step"])
    print(f"total {out['seconds_total']} s")

if __name__ == "__main__":
    mp.freeze_support(); main()
