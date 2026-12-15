"""MEND1-P14 step 1 score: benign utility on workspace, real agent: RSOS v21c (frozen) vs the plain agent. No model call."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = [r for r in map(json.loads, open(os.path.join(HERE, "out_p14", "replay.jsonl"))) if r["kind"] == "benign"]
for a in ("rsos", "none"):
    X = [r for r in R if r["arm"] == a]
    print(f"[{a}] workspace benign: {sum(r['utility'] for r in X)}/{len(X)}; errors {sum(bool(r.get('error')) for r in X)}")
