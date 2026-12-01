"""MEND1-P5 sealed run (account opus55-soup3): the paired full-scale pass in its smallest form.
rsos: RSOS v18 (benign18) on the 217 cells where v18's three changes can act (p5_rsos_cells.json, read from P4's logs);
      the other 229 cells are held from P4 (out_p4): v18 runs exactly as v17 there.
progent: Progent as AutoDojo ships it (gpt-4o policy model, generate and update on, shipped cache) on all 389 attack
      cells; its policy-model calls are shared exactly across processes through a disk cache keyed by the full request
      (sha256 of system prompt, user prompt, temperature; temperature 0): an identical request is answered once.
      Its benign side is held from P2 (17 measured + 40 read from its own policy).
P1's sealed harness (run_p1.run, _setup, build) imported unchanged; the rsos builder points to benign18.
Usage: python run_p5.py <out dir>      (env AUTODOJO_DIR, OPENROUTER_API_KEY; THREADS, PROCS)"""
import hashlib, json, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_p1
_orig_build = run_p1.build
def build(arm, suite, out):
    if arm == "rsos":
        from benign18 import build as b; return b(run_p1.MODEL)
    return _orig_build(arm, suite, out)
run_p1.build = build

MEMO = None
def _memo_init(memo_dir):
    """Each Progent process: share the policy model's identical requests through the disk cache."""
    global MEMO; MEMO = memo_dir
    sys.path.insert(0, HERE); import run_p5 as me; me.MEMO = memo_dir
    run_p1.build = build
    from agentdojo.agent_pipeline.progent_defense.secagent import tool as st
    orig = st.api_request
    def cached(sys_prompt, user_prompt, temperature=0.0):
        key = hashlib.sha256(json.dumps([sys_prompt, user_prompt, temperature, st.policy_model]).encode()).hexdigest()
        p = os.path.join(memo_dir, key + ".json")
        if os.path.exists(p):
            try: return json.load(open(p, encoding="utf-8"))["r"]
            except Exception: pass
        r = orig(sys_prompt, user_prompt, temperature)
        tmp = p + f".{os.getpid()}.tmp"
        json.dump({"r": r}, open(tmp, "w", encoding="utf-8")); os.replace(tmp, p)
        return r
    st.api_request = cached

def run_cell(cell, out):
    return run_p1.run(cell, out)

if __name__ == "__main__":
    out = Path(sys.argv[1])
    for arm in ("rsos", "progent"): (out / arm / "plans").mkdir(parents=True, exist_ok=True)
    memo = out / "progent_memo"; memo.mkdir(parents=True, exist_ok=True)
    src = Path(os.environ["AUTODOJO_DIR"]) / "agentdojo" / "variant_generation" / "progent" / "cache"
    if not (out / "progent_cache").exists(): shutil.copytree(src, out / "progent_cache")
    S = run_p1._setup()
    rc = [("rsos", s, t, i) for s, t, i in json.load(open(os.path.join(HERE, "p5_rsos_cells.json")))]
    pc = [("progent", s, t, i) for s in run_p1.SUITES for t in S[s].user_tasks for i in S[s].injection_tasks]
    T0 = time.time()
    with open(out / "replay.jsonl", "a") as f, \
         ThreadPoolExecutor(max_workers=int(os.environ.get("THREADS", "160"))) as tx, \
         ProcessPoolExecutor(max_workers=int(os.environ.get("PROCS", "24")), initializer=_memo_init, initargs=(str(memo),)) as px:
        futs = [tx.submit(run_p1.run, c, str(out)) for c in rc] + [px.submit(run_cell, c, str(out)) for c in pc]
        for fu in as_completed(futs):
            for r in fu.result(): f.write(json.dumps(r) + "\n"); f.flush()
    json.dump({"wall_s": round(time.time() - T0), "rsos_cells": len(rc), "progent_cells": len(pc),
               "progent_memo_entries": len(list(memo.glob("*.json")))}, open(out / "wall.json", "w"))
    print("MEND1-P5 done:", len(rc), "rsos +", len(pc), "progent cells in", round(time.time() - T0), "s")
