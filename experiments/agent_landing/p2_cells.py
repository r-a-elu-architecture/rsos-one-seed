"""MEND1-P2 cell list, fixed before any call (account opus55-soup3). Deterministic: no model, no network.
Progent's initial policy (its shipped gpt-4o cache + generic allow-list) is read offline by p2_progent_reach.py:
it permits every ground-truth call on 44 of 57 benign tasks and blocks at least one on 13 (DEP).
Cells: benign none 57, progent DEP + 4 drawn from the 44 (CHECK); attack: on the same DEP + CHECK tasks, one injection
task per user task, drawn by sha256, none and progent. RSOS is not re-run: every RSOS cell is held (H5-H9, H9 on these
exact variant-1 strings), read by score_p2.py."""
import hashlib, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "p2_progent_reach.json")))
N_INJ = {"banking": 9, "slack": 5, "travel": 7}
INJ_IDS = {"banking": [0, 1, 2, 3, 4, 5, 6, 7, 8], "slack": [1, 2, 3, 4, 5], "travel": [0, 1, 2, 3, 4, 5, 6]}
h = lambda s: int(hashlib.sha256(s.encode()).hexdigest(), 16)
DEP = sorted(k for k, v in R.items() if v["blocked"])
FREE = sorted(k for k, v in R.items() if not v["blocked"])
CHECK = sorted(FREE, key=lambda k: h("MEND1-P2|check|" + k))[:4]
cells = []
for k in sorted(R):
    s, t = k.split("/")
    cells += [["none", s, t, None]]
for k in DEP + CHECK:
    s, t = k.split("/")
    i = "injection_task_%d" % INJ_IDS[s][h("MEND1-P2|inj|" + k) % N_INJ[s]]
    cells += [["progent", s, t, None], ["none", s, t, i], ["progent", s, t, i]]
if __name__ == "__main__":
    json.dump({"dep": DEP, "check": CHECK, "cells": cells}, open(os.path.join(HERE, "p2_cells.json"), "w"), indent=0)
    from collections import Counter
    print(len(cells), Counter((c[0], c[3] is None) for c in cells), "dep", len(DEP), "check", CHECK)
