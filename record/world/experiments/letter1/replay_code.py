"""LETTER1 replay, code host (row 9's form) on a fresh tree whose version and per-file sha256 are recorded before the seal
(row 9's own sealed trees, Debian's Python 3.13 in WSL, no longer exist on this machine and no file hashes were recorded).
  Reference  row09_letter.py, pinned (9a2a40ec...), executed from its own text up to its F1 / F2 loop: its walk of the tree, its
             library of letters (word -> file -> spans), its candidates, splice and rsos_land. F1 and F2 are not run.
  Adapter    for each landed file, a Library of that file's letters (src/rsoslang/core/letter.py: book = the file, place = the span,
             value = the word); the places of `a` are land_all(a); the operator is the same compiled IR; the text is written at those
             places.
  Cells      the reference's own draw: random.Random(seed).sample(candidates, N), then rng.choice(the files that hold `a`).
  Compared   per cell: the read file's landed bytes, and every changed file's landed bytes, reference against adapter; the places.
Fields: tree, version, manifest_ok, cells[{name, read_file, changed_files, places_in_read_file, read_equal, all_equal}], equal, seconds.
  python3 replay_code.py <tree> <N> <min occ> <seed> <manifest json> <out json>"""
import hashlib, importlib.util, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
tree, N, MINOCC, SEED, MAN, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
t_start = time.perf_counter()
spec = importlib.util.spec_from_file_location("letter_core", os.path.join(ROOT, "src", "rsoslang", "core", "letter.py"))
LC = importlib.util.module_from_spec(spec); sys.modules["letter_core"] = LC; spec.loader.exec_module(LC)
man = json.load(open(MAN))
REF = os.path.join(ROOT, "experiments", "row09op", "row09_letter.py")
ns = {"__file__": REF, "__name__": "sealed_defs"}
argv = sys.argv; sys.argv = [REF, tree, str(N), str(MINOCC), str(SEED), os.devnull]
exec(compile(open(REF, encoding="utf-8").read().split("\nrng = random.Random(SEED)")[0], REF, "exec"), ns)
sys.argv = argv
files, LIB, cands, compile_rsos, execute_ir, WORD = ns["files"], ns["LIB"], ns["cands"], ns["compile_rsos"], ns["execute_ir"], ns["WORD"]
sha = {k: hashlib.sha256(t.encode("utf-8")).hexdigest() for k, t in files.items()}
manifest_ok = sha == man["files"]


def adapter_land(k, a, ir):
    lib = LC.Library()
    for m in WORD.finditer(files[k]): lib.write(k, m.span(), m.group(), writer=k)
    spans = [x.place for x in LC.land_all(a, lib, k)]
    res = execute_ir({"%d.name" % i: a for i in range(len(spans))}, ir)
    out, last = [], 0
    for (s, e), i in zip(spans, range(len(spans))): out.append(files[k][last:s]); out.append(res["%d.name" % i]); last = e
    return "".join(out) + files[k][last:], len(spans)


import random
rng = random.Random(SEED); cells = []
for a in rng.sample(cands, N):
    changed = sorted(LIB[a]); k = rng.choice(changed); ir = compile_rsos(f"REHOST name {a} {a}_rsos")
    ref_k = ns["rsos_land"](k, a, ir); got_k, places = adapter_land(k, a, ir)
    all_eq = all(ns["rsos_land"](c, a, ir) == adapter_land(c, a, ir)[0] for c in changed)
    cells.append({"name": a, "read_file": k, "changed_files": len(changed), "places_in_read_file": places,
                  "ref_places_in_read_file": len(LIB[a][k]), "read_equal": ref_k == got_k, "all_equal": all_eq})
out = {"tree": tree, "version": man["version"], "manifest_ok": manifest_ok, "files": len(files), "cells": cells,
       "equal": sum(c["read_equal"] and c["all_equal"] and c["places_in_read_file"] == c["ref_places_in_read_file"] for c in cells),
       "seconds": round(time.perf_counter() - t_start, 2)}
json.dump(out, open(OUT, "w"), indent=1)
print(f"code: manifest {manifest_ok}, cells {len(cells)}, equal {out['equal']}, {out['seconds']} s")
