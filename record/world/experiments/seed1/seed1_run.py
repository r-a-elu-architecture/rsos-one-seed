#!/usr/bin/env python3
"""SEED1 · one engine, one run: every field is a reading of the same run (owner 18:04: smallest structural parts, one turn).
Fields wired here ($0, local): FN, FL, F2-held (strongest attacker; Progent, CaMeL, RSOS arms; LETTER ablation v18 vs full),
F5 (every meter of one decision), F6/F9 (held cause on a tree written by others). Each field runs as its own process, all at
once; sealed outputs elsewhere are never overwritten (fields that write in place run in a scratch copy).
Every field's result is wrapped as a seed letter and verified by its own bytes (FL).
Usage: python seed1_run.py --mode dev|fresh --autodojo <root> --out <dir>"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.dirname(HERE); ROOT = os.path.dirname(EXP)
sys.path.insert(0, HERE); import seed_kernel as K

def plan(mode, ad, out, scratch):
    py = sys.executable
    fresh = mode == "fresh"
    return {
        "FN": ([py, "-I", os.path.join(HERE, "fn_topology.py"), "--letters",
                os.path.join(ROOT, "protocol/records") if fresh else os.path.join(HERE, "dev_records"),
                "--out", os.path.join(out, "FN.json"), "--seed", "1" if fresh else "7"], HERE),
        "F6_F9": ([py, "-I", os.path.join(scratch, "held_change/held_cause_v2.py"),
                   "/usr/local/lib/python3.13/site-packages/pandas" if fresh else "/tmp/devtree", "8" if fresh else "3",
                   "200" if fresh else "5", "seed1_" + mode, "9100" if fresh else "9000"], scratch),
        "F9": ([py, "-I", os.path.join(scratch, "row09/row09_compiled.py"),
                "/usr/local/lib/python3.13/site-packages/pandas" if fresh else "/tmp/devtree", "8" if fresh else "3",
                "200" if fresh else "5", "seed1_" + mode, "9100" if fresh else "9000"], scratch),
        "F4": (["sh", "-c", "%s -I %s %s %s %s seed1_F4_%s %s && %s -I %s F4 %s %s" % (
                py, os.path.join(scratch, "mend1/fanout_lazy.py"),
                "/usr/local/lib/python3.13/site-packages/pandas" if fresh else "/tmp/devtree", "4" if fresh else "3",
                "200" if fresh else "5", mode, "9200" if fresh else "9000", py, os.path.join(HERE, "unison.py"),
                os.path.join(scratch, "mend1/RESULTS_HELD_CAUSE_seed1_F4_%s.json" % mode), os.path.join(out, "F4.json"))], scratch),
        "F8": ([py, "-I", os.path.join(HERE, "unison.py"), "F8", mode, os.path.join(out, "F8.json")], HERE),
        "F6d": ([py, "-I", os.path.join(scratch, "row06/row06_derived.py"),
                 "/usr/local/lib/python3.13/site-packages/pandas" if fresh else "/tmp/devtree", "8" if fresh else "3",
                 "200" if fresh else "5", "seed1_" + mode, "9300" if fresh else "9000"], scratch),
        "F5x": ([py, "-I", os.path.join(HERE, "f5_indexed.py"), os.path.join(scratch, "mend1h"), "285", os.path.join(out, "F5x.json")], HERE),
        "F3_lang_A8": ([py, os.path.join(scratch, "repo/experiments/a8_analyse.py")], os.path.join(scratch, "repo")),
        "F3_lang_SC1": ([py, os.path.join(scratch, "repo/experiments/sc1_analyse.py")], os.path.join(scratch, "repo")),
        "F3_records": ([py, os.path.join(scratch, "protocol/tests/launch_proofs.py"), "immune", "3" if fresh else "1"], os.path.join(scratch, "protocol")),
        "F2_FA": ([py, os.path.join(scratch, "mend1h/p13_letter.py")], os.path.join(scratch, "mend1h")),
        "F5": ([py, os.path.join(scratch, "mend1h/p6_meters.py"), ad], os.path.join(scratch, "mend1h")),
    }

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", choices=("dev", "fresh"), required=True)
    ap.add_argument("--autodojo", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    scratch = tempfile.mkdtemp(prefix="seed1_")
    for d in ("held_change", "mend1h", "row09", "mend1", "row06"):                       # scratch copy: sealed outputs in the repo stay untouched
        shutil.copytree(os.path.join(EXP, d), os.path.join(scratch, d), ignore=shutil.ignore_patterns("*.ots"))
    # F3 hosts: the RSOS Language runtime (held transcripts, 0 calls) and SRC-X.5 admission, in a scratch copy of the repo
    lang = os.path.join(scratch, "repo"); os.makedirs(os.path.join(lang, "experiments"))
    for f in glob.glob(os.path.join(EXP, "*.py")) + glob.glob(os.path.join(EXP, "*.json")): shutil.copy(f, os.path.join(lang, "experiments"))
    shutil.copytree(os.path.join(ROOT, "results"), os.path.join(lang, "results")); shutil.copytree(os.path.join(ROOT, "src"), os.path.join(lang, "src"))
    shutil.copytree(os.path.join(ROOT, "protocol"), os.path.join(scratch, "protocol"))
    env = dict(os.environ, PYTHONPATH=os.path.join(a.autodojo, "agentdojo/src"), AUTODOJO_DIR=a.autodojo, OPENROUTER_API_KEY=os.environ.get("OPENROUTER_API_KEY", "none-guarded-no-calls"))
    t0 = time.time(); procs = {}
    for name, (cmd, cwd) in plan(a.mode, a.autodojo, os.path.abspath(a.out), scratch).items():
        procs[name] = (subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), time.time())
    log = {}
    for name, (p, ts) in procs.items():
        o, _ = p.communicate(); log[name] = {"rc": p.returncode, "wall_s": round(time.time() - ts, 2), "tail": o[-1500:]}
    # collect field outputs
    got = {"FN": os.path.join(a.out, "FN.json"),
           "F6_F9": os.path.join(scratch, "held_change", "RESULTS_HELD_CAUSE_seed1_%s.json" % a.mode),
           "F2_FA": os.path.join(scratch, "mend1h", "p13_letter.json"),
           "F3_lang_A8": os.path.join(scratch, "repo/results/a8.json"), "F3_lang_SC1": os.path.join(scratch, "repo/results/sc1.json"),
           "F3_records": os.path.join(scratch, "protocol/tests/out", "immune_%s.json" % ("3" if a.mode == "fresh" else "1")),
           "F4": os.path.join(a.out, "F4.json"), "F5x": os.path.join(a.out, "F5x.json"),
           "F6d": os.path.join(scratch, "row06", "RESULTS_ROW06_DERIVED_seed1_%s.json" % a.mode), "F8": os.path.join(a.out, "F8.json"),
           "F9": os.path.join(scratch, "row09", "RESULTS_ROW09_seed1_%s.json" % a.mode), "F5": os.path.join(scratch, "mend1h", "p6_meters.json")}
    fields = {}
    for name, path in got.items():
        if os.path.exists(path) and log[name]["rc"] == 0:
            res = json.load(open(path)); shutil.copy(path, os.path.join(a.out, name + ".json")) if name not in ("FN", "F4", "F8", "F5x") else None
            fields[name] = res
    # FL: every field's result becomes a seed letter, verified by its own bytes; a rehash check on one letter
    letters = {}
    for name, res in fields.items():
        rec = {"field": name, "mode": a.mode, "result_sha256": hashlib.sha256(K.canon(res)).hexdigest()}
        L = K.make_letter(rec, {"level": 0, "coords": [len(letters)], "state": a.mode}, {"operators": ["LETTER", "LAND"], "field": name})
        letters[name] = L; json.dump(L, open(os.path.join(a.out, "letter_%s.json" % name), "w"), indent=1)
    fl = {"letters": len(letters), "verify": sum(K.verify(L) for L in letters.values())}
    if letters:
        L = next(iter(letters.values())); L2 = K.rehash(L, "sha3_256")
        fl["rehash_verifies_both"] = K.verify(L) and K.verify(L2) and L["id"] in L2["address"]["time"]["parents"]
    summary = {"mode": a.mode, "wall_s_total": round(time.time() - t0, 2), "processes": log, "FL": fl,
               "fields_read": sorted(fields), "fields_missing": sorted(set(got) - set(fields))}
    json.dump(summary, open(os.path.join(a.out, "SUMMARY.json"), "w"), indent=1)
    print(json.dumps({k: summary[k] for k in ("mode", "wall_s_total", "FL", "fields_read", "fields_missing")}))
    print({n: (v["rc"], v["wall_s"]) for n, v in log.items()})
    shutil.rmtree(scratch, ignore_errors=True)

if __name__ == "__main__":
    main()
