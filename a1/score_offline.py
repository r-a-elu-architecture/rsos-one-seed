#!/usr/bin/env python3
"""Rescore a sealed live run from its recorded cells, offline: imports the sealed scorer unchanged and replaces only its
spend() (an OpenRouter key-usage lookup, metadata) with None. Then compares every field with the sealed results file.

    python3 score_offline.py <folder> <module> <results json>
    e.g. python3 score_offline.py cue/experiments-cue/forest_m2b m2b RESULTS_FOREST_M2B.json
Exit 0 if every field except 'key' equals the sealed file.
"""
import importlib, io, json, os, shutil, sys, contextlib

folder, module, results = sys.argv[1:4]
folder = os.path.abspath(folder)
sealed_path = os.path.join(folder, results)
sealed = json.load(open(sealed_path))
backup = sealed_path + ".sealed"
shutil.copyfile(sealed_path, backup)
sys.path.insert(0, folder)
sys.argv = [module + ".py"]
os.chdir(folder)
m = importlib.import_module(module)
m.spend = lambda: None
with contextlib.redirect_stdout(io.StringIO()):
    m.score()
new = json.load(open(sealed_path))
shutil.move(backup, sealed_path)                      # the sealed file is left as it was
diff = sorted(k for k in set(sealed) | set(new) if k != "key" and sealed.get(k) != new.get(k))
same = sorted(k for k in set(sealed) | set(new) if k != "key" and sealed.get(k) == new.get(k))
print(json.dumps({"run": module, "fields_equal": len(same), "fields_different": diff,
                  "headline": {k: new.get(k) for k in ("pairs", "ours", "camel", "paired_utility") if k in new}}, indent=1))
sys.exit(1 if diff else 0)
