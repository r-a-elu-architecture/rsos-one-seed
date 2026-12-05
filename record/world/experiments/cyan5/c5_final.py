"""CYAN5 final table (after the seal; no sealed file changed): the sealed c5_table.py, unchanged, with the second crash
re-run's records (rows 1p, 2, 11: tags _c5run_a1p, _c5run_a2, _c5run_a11; row 6 alone: _c5run_r6) laid over the first
fresh pass's crash records, which stay on file; then the addendum (c5_addendum.py).
  python c5_final.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c5_table as T, c5_addendum as A
_orig = T.row2
EXTRA = {"_c5run": ["_c5run_a1p", "_c5run_a2", "_c5run_a11", "_c5run_r6"]}

def row2(mode, tag):
    out = _orig(mode, tag)
    for e in EXTRA.get(tag, []):
        if os.path.isfile(os.path.join(T.C1, f"RESULTS_CYAN1_{mode}{e}.json")): out.update(_orig(mode, e))
    return out

T.row2 = row2; sys.argv = ["c5_table.py", "run", os.path.join(HERE, "RESULTS_CYAN5.md"), os.path.join(HERE, "RESULTS_CYAN5.json")]
T.main(); A.main()
