"""LETTER1 run: every host at once (one process per task; the series at most SERIES_MAX at once), wall = from the first start to the
last end, measured; then each host's comparison read from its output.
  agents P9   replay_agents.py p9                      (389 cells)
  agents P14  replay_agents.py p14 0 240               (the prefix: cells 0 .. 239 in P14's order, one process)
  code        wsl_code.sh 8 9201                       (WSL Ubuntu, /usr/lib/python3.14, 8 seeded cells)
  series      replay_series.py <name>                  (the 10 UTSA run series)
Fields: wall_s, hosts{p9, p14, code, series}{compared, equal, differ}, all_equal, crashed[].
  python replay_all.py <tag>"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
tag = sys.argv[1]; OUT = os.path.join(HERE, "out_" + tag); os.makedirs(OUT, exist_ok=True)
SERIES_MAX = 2
SERIES = json.load(open(os.path.join(ROOT, "experiments", "row03l", "UTSA_PARITY_STEPS.json")))["steps"]
env = dict(os.environ, AUTODOJO_DIR="F:/FROM_CLAUDE/AutoDojo", OPENROUTER_API_KEY="placeholder-no-network",
           R3L_DATA="F:/FROM_CLAUDE/utsa_tcpd")
py = sys.executable; t0 = time.time()
procs = {"p9": subprocess.Popen([py, os.path.join(HERE, "replay_agents.py"), "p9", os.path.join(OUT, "p9.json")], env=env),
         "p14": subprocess.Popen([py, os.path.join(HERE, "replay_agents.py"), "p14", os.path.join(OUT, "p14.json"), "0", "240"], env=env),
         "code": subprocess.Popen(["wsl", "-d", "Ubuntu", "--", "sh", "/mnt/f/FROM_CLAUDE/RSOS-Multimodal-World/experiments/letter1/wsl_code.sh",
                                   "8", "9201", f"out_{tag}/code.json"], env=env)}
queue = list(SERIES); live = []
while queue or live:
    live = [p for p in live if p.poll() is None]
    while queue and len(live) < SERIES_MAX:
        nm = queue.pop(0); p = subprocess.Popen([py, os.path.join(HERE, "replay_series.py"), nm, os.path.join(OUT, f"series_{nm}.json")], env=env)
        procs["series:" + nm] = p; live.append(p)
    time.sleep(0.2)
rc = {k: p.wait() for k, p in procs.items()}; wall = time.time() - t0
crashed = [k for k, c in rc.items() if c != 0]
J = lambda f: json.load(open(os.path.join(OUT, f))) if os.path.exists(os.path.join(OUT, f)) else None
p9, p14, code = J("p9.json"), J("p14.json"), J("code.json"); ser = [J(f"series_{nm}.json") for nm in SERIES]
hosts = {"p9": {"compared": p9 and p9["compared"], "equal": p9 and p9["equal"], "differ": p9 and len(p9["differ"]), "net": p9 and p9["net"]},
         "p14": {"compared": p14 and p14["compared"], "equal": p14 and p14["equal"], "differ": p14 and len(p14["differ"]),
                 "imm_added": p14 and p14["imm_added"], "net": p14 and p14["net"]},
         "code": {"compared": code and len(code["cells"]), "equal": code and code["equal"], "manifest_ok": code and code["manifest_ok"]},
         "series": {"compared": sum(1 for s in ser if s), "equal": sum(1 for s in ser if s and s["cps_equal"] and s["letters_equal"])}}
all_equal = not crashed and all(h["compared"] and h["compared"] == h["equal"] for h in hosts.values()) and bool(code and code["manifest_ok"])
out = {"tag": tag, "wall_s": round(wall, 1), "hosts": hosts, "all_equal": all_equal, "crashed": crashed}
json.dump(out, open(os.path.join(HERE, f"RESULTS_LETTER1_{tag}.json"), "w", newline="\n"), indent=1); print(json.dumps(out))
