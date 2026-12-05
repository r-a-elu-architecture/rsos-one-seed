"""CYAN5: the fresh API spend, estimated before the draw from this pass's development ledger (per-call cost per model and
arm) and the fresh call counts: SQuAD RAG 60 questions x 2 models; rows 1p, 2, 11 at 6 questions (dev ran 4)."""
import json, os, time, collections
C1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cyan1")
t0 = time.mktime(time.strptime("2026-11-28 22:02:00", "%Y-%m-%d %H:%M:%S")); rag = collections.defaultdict(list); rows = 0.0
for l in open(os.path.join(C1, "API_LEDGER_dev.jsonl"), encoding="utf-8"):
    d = json.loads(l)
    if d["t"] < t0 or d["tag"] == "c5-stalltest": continue
    if d["tag"] == "c3-rag": rag[d["model"]].append(d["cost"])
    else: rows += d["cost"]
squad = sum(60 * sum(v) / len(v) for v in rag.values()); rws = rows * 6 / 4 / 2      # the rows' dev spend covers 2 passes (first + re-run)
run = sum(json.loads(l)["cost"] for l in open(os.path.join(C1, "API_LEDGER_run.jsonl"), encoding="utf-8") if l.strip())
dev = sum(json.loads(l)["cost"] for l in open(os.path.join(C1, "API_LEDGER_dev.jsonl"), encoding="utf-8") if l.strip())
print(f"FRESH API ESTIMATE: SQuAD RAG ${squad:.2f} + rows 1p/2/11 ${rws:.2f} = ${squad + rws:.2f} (range about x0.7 to x1.3); "
      f"run ledger now ${run:.2f}, after about ${run + squad + rws:.2f} (client run cap $20); development ledger now ${dev:.2f} (owner stop rule $12)")
