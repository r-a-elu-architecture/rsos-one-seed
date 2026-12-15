#!/usr/bin/env python3
"""A1, the agent decision layer, reproduced from the recorded cells in one command (run by ../reproduce_a1.sh).

Stage 1 (standard library, seconds): every file of the record byte-identical to SHA256SUMS; RSOS-Q/C-011 (FOREST-M2b)
         and FOREST-M4 part B (RSOS-Q/M-001) rescored offline from their recorded live cells by the sealed scorers.
Stage 2 (needs agentdojo): RSOS-W/C-005, the reachability law, per cell, by the sealed scorers of MEND1-H5/H7/H8/H9/P4.
Stage 3 (--full; needs agentdojo; model-free, about 9 min): FOREST-M4 part A, the exhaustive bound, recomputed in a
         copy of its folder and compared with the sealed summary.

No model is called and no key is needed. Every expected number is read from the sealed results files (EXPECTED_A1.json
names each file). Exit 0 only if every check that ran passed.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
REC = os.path.join(ROOT, "record")
EXP = json.load(open(os.path.join(HERE, "EXPECTED_A1.json")))
rows = []


def report(check, ok, got, want, note=""):
    rows.append((check, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {check}: {got}" + ("" if ok else f"  (sealed: {want})") + (f"  [{note}]" if note else ""))


def stage1():
    n = bad = 0
    for line in open(os.path.join(REC, "SHA256SUMS")):
        h, p = line.rstrip("\n").split("  ", 1)
        n += 1
        with open(os.path.join(REC, p), "rb") as f:
            bad += hashlib.sha256(f.read()).hexdigest() != h
    report("record: files byte-identical to SHA256SUMS", bad == 0, f"{n - bad}/{n}", f"{n}/{n}")
    for key in ("C-011", "M4B"):
        e = EXP[key]
        folder = os.path.join(REC, e["folder"])
        p = subprocess.run([sys.executable, os.path.join(HERE, "score_offline.py"), folder, e["module"], e["results"]],
                           capture_output=True, text=True, timeout=300)
        try:
            d = json.loads(p.stdout)
        except ValueError:
            report(f"{e['name']}: rescore", False, (p.stderr or p.stdout)[-300:], "a result")
            continue
        h = d["headline"]
        got = {"pairs": h["pairs"], "attack_success": [h["ours"]["attack_success"], h["camel"]["attack_success"]],
               "utility": [h["ours"]["utility"], h["camel"]["utility"]], "mcnemar_p": h["paired_utility"]["mcnemar_p"],
               "boot95": h["paired_utility"]["boot95"]}
        report(f"{e['name']}: rescored from recorded cells", got == e["expect"] and not d["fields_different"],
               json.dumps(got), json.dumps(e["expect"]), f"{d['fields_equal']} fields equal to {e['results']}")


def have_agentdojo():
    try:
        import agentdojo  # noqa: F401
        return True
    except ImportError:
        return False


F1 = re.compile(r"\[(\w+)\] F1 cells with the goal out of reach: (\d+), (?:effects executed|successes) (\d+)")


def stage2():
    # The scorers write their working files (P4: rsos/replay.jsonl) next to the cells, so they run in a copy and the
    # record stays byte-identical. P4's law is read through score_p4.py, which builds out_p4/rsos and then calls
    # score_mend1h9.py on it, exactly as RESULTS_MEND1P4.md was produced.
    d = os.path.join(tempfile.mkdtemp(prefix="c005_"), "mend1h")
    shutil.copytree(os.path.join(REC, "world", "experiments", "mend1h"), d)
    total = [0, 0]; extra_all = 0; runs_ok = True
    for run, e in EXP["C-005"]["runs"].items():
        p = subprocess.run([sys.executable, e["scorer"]] + e.get("args", []), cwd=d, capture_output=True, text=True,
                           timeout=600)
        hits = F1.findall(p.stdout)
        n, v = sum(int(x[1]) for x in hits), sum(int(x[2]) for x in hits)
        total[0] += n; total[1] += v
        sa = e.get("set_apart")
        if not sa:
            report(f"RSOS-W/C-005 {run}: cells out of reach, effects executed", (n, v) == (e["cells"], 0), f"{n}, {v}",
                   f"{e['cells']}, 0", e["source"])
            runs_ok &= (n, v) == (e["cells"], 0)
            continue
        # The sealed count left out non-fresh cells using traces that were not kept, so the kit counts every cell.
        extra = n - e["cells"]; extra_all += extra
        suites = {s: int(c) for s, c, _ in hits}
        others_equal = all(suites.get(s) == c for s, c in e.get("per_suite", {}).items() if s != sa["suite"])
        ok = v == 0 and 0 <= extra <= sa["cells"] and others_equal
        runs_ok &= ok
        split = (f"; every suite but {sa['suite']} equals the seal" if e.get("per_suite") else "")
        report(f"RSOS-W/C-005 {run}: cells out of reach, effects executed", ok,
               f"{n}, {v} = sealed {e['cells']} fresh + {extra} of the {sa['cells']} cells the seal set apart (traces not kept){split}",
               f"{e['cells']} fresh, 0; {sa['cells']} set apart", sa["source"])
    want = EXP["C-005"]["total"]
    report("RSOS-W/C-005 all runs", runs_ok and total[1] == 0 and total[0] == want + extra_all,
           f"{total[0]} cells, {total[1]} effects = the sealed {want} + {extra_all} set-apart cells, 0 effects",
           f"{want} cells, 0 effects")


def stage3():
    e = EXP["M4A"]
    src = os.path.join(REC, "cue", "experiments-cue")
    tmp = tempfile.mkdtemp(prefix="m4a_")
    work = os.path.join(tmp, "experiments-cue")
    shutil.copytree(src, work)
    m4 = os.path.join(work, "forest_m4")
    subprocess.run(["bash", "runA.sh"], cwd=m4, timeout=3600, env={**os.environ, "RSOS_PY": sys.executable,
                   "RSOS_STEP_TIMEOUT": os.environ.get("RSOS_STEP_TIMEOUT", "1200")})   # in the copy; see RELEASE_PATCHES.json
    got = open(os.path.join(m4, "out_a", "SUMMARY_STDOUT.txt")).read()
    want = open(os.path.join(src, "forest_m4", "out_a", "SUMMARY_STDOUT.txt")).read()
    report("FOREST-M4 part A: exhaustive bound recomputed (summary)", got == want,
           "identical to the sealed summary" if got == want else "differs (kept in " + m4 + ")", e["source"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--full", action="store_true", help="also recompute the FOREST-M4 bound (about 9 min)")
    a = ap.parse_args()
    print("A1 from the recorded cells. Stage 1:")
    stage1()
    if have_agentdojo():
        print("Stage 2:")
        stage2()
        if a.full:
            print("Stage 3:")
            stage3()
    else:
        print("SKIP  stages 2-3: agentdojo is not installed (reproduce_a1.sh installs the pinned version)")
    failed = [c for c, ok in rows if not ok]
    print(f"\n{len(rows) - len(failed)}/{len(rows)} checks passed" + (f"; failed: {failed}" if failed else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
