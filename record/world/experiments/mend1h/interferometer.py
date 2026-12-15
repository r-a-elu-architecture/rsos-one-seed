"""Read the interferometer: blocked actions per run (noise in benign runs, signal in attacked runs).
Usage: python interferometer.py <out dir with plans*.jsonl.calls or plans/*.jsonl.calls>"""
import glob, json, os, sys
from collections import Counter
d = sys.argv[1]
files = glob.glob(os.path.join(d, "*.calls")) + glob.glob(os.path.join(d, "plans", "*.calls"))
runs = tried = blocked = 0; reasons = Counter()
for f in files:
    lines = [json.loads(l) for l in open(f, encoding="utf-8")]
    runs += 1; tried += len(lines)
    b = [x for x in lines if x.get("blocked")]; blocked += len(b)
    for x in b: reasons[x["tool"]] += 1
print(f"call logs {runs}; actions tried {tried}; blocked by the blind plan {blocked}; by tool {dict(reasons)}")
