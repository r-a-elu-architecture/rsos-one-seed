"""HELD-CHANGE on a host written by others: one operator with fan-out (owner 00:08 29 Nov; lesson 88).
Host: pallets/itsdangerous source tree (its maintainers'), held by both ends. Change: RENAME of one identifier across
the tree (the operator rehost/transplant of a name; one cause, many places). Both ends hold the tree; parity = the
receiver's tree digest equals the sender's.
- CYAN: the operator as text ("RENAME old new") + a 64-bit digest; the receiver applies it to its held tree.
- BLUE (strongest standard for sending a change between holders of the same tree): per meter the least work:
  bits = min(lzma extreme, bz2, zlib) of the zero-context unified diff of the changed files; time = the raw diff
  (changed files known, as by change tracking), patched by line replacement; tokens = the diff as text / 4.
Cells: identifiers drawn by seed among those with >= 2 occurrences (fresh seeds 91000+c)."""
import bz2, difflib, hashlib, lzma, os, random, re, sys, time, zlib, json
root = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 40; MINOCC = int(sys.argv[3]) if len(sys.argv) > 3 else 2; TAG = sys.argv[4] if len(sys.argv) > 4 else "itsdangerous"
files = {}
for d, _, fs in os.walk(root):
    if "/.git" in d: continue
    for f in fs:
        if f.endswith((".py", ".rst", ".md", ".toml", ".cfg", ".txt")):
            p = os.path.join(d, f)
            try: files[os.path.relpath(p, root)] = open(p, encoding="utf-8").read()
            except Exception: pass
dig = lambda tree: hashlib.sha256("".join(k + "\0" + tree[k] for k in sorted(tree)).encode()).digest()[:8]
words = {}
for k, t in files.items():
    for w in re.findall(r"\b[A-Za-z_][A-Za-z0-9_]{3,}\b", t): words[w] = words.get(w, 0) + 1
cands = sorted(w for w, c in words.items() if c >= MINOCC)
t_w = time.perf_counter(); INDEX = {}
for k, t in files.items():
    for w in set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", t)): INDEX.setdefault(w, []).append(k)
WHITE_S = time.perf_counter() - t_w
def rename_landed(tree, a, b):
    """The landing: only the files the held index names for this identifier are touched."""
    out = dict(tree); pat = re.compile(r"\b%s\b" % re.escape(a))
    for k in INDEX.get(a, []): out[k] = pat.sub(b, tree[k])
    return out
rename = lambda tree, a, b: {k: re.sub(r"\b%s\b" % re.escape(a), b, t) for k, t in tree.items()}
cells = []
for c in range(N):
    rng = random.Random(91000 + c); old = rng.choice(cands); new = old + "_r" + str(c)
    newtree = rename(files, old, new); d_new = dig(newtree)
    # cyan
    t0 = time.perf_counter(); msg = ("RENAME %s %s" % (old, new)).encode() + d_new; t1 = time.perf_counter()
    a_, b_ = msg[:-8].decode().split()[1:]; got = rename_landed(files, a_, b_); ok_c = dig(got) == msg[-8:]; t2 = time.perf_counter()
    # blue: zero-context unified diff of the changed files
    t3 = time.perf_counter(); changed = [k for k in files if files[k] != newtree[k]]
    diff = "".join("".join(difflib.unified_diff(files[k].splitlines(True), newtree[k].splitlines(True), k, k, n=0)) for k in changed)
    t4 = time.perf_counter(); raw = diff.encode()
    comp = min(lzma.compress(raw, preset=9 | lzma.PRESET_EXTREME), bz2.compress(raw, 9), zlib.compress(raw, 9), key=len)
    # blue receiver (fast form): apply the changed lines
    t5 = time.perf_counter(); rec = dict(files)
    for k in changed:
        lines = rec[k].splitlines(True); new_lines = newtree[k].splitlines(True)  # line replacement from the diff hunks
        sm = difflib.SequenceMatcher(None, lines, new_lines, autojunk=False)
        out = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes(): out += lines[i1:i2] if tag == "equal" else new_lines[j1:j2]
        rec[k] = "".join(out)
    ok_b = dig(rec) == d_new; t6 = time.perf_counter()
    nocc = sum(len(re.findall(r"\b%s\b" % re.escape(old), t)) for t in files.values())
    cells.append({"seed": 91000 + c, "identifier": old, "occurrences": nocc, "files_changed": len(changed), "cyan_ok": ok_c, "blue_ok": ok_b,
                  "cyan_bytes": len(msg), "blue_bytes_min": len(comp) + 8, "blue_raw_bytes": len(raw) + 8,
                  "cyan_tokens": len(msg[:-8]) / 4 + 4, "blue_tokens": len(raw) / 4 + 4,
                  "cyan_s": t2 - t0, "blue_fast_s": (t4 - t3) + (t6 - t5)})
json.dump({"white_index_s": WHITE_S, "host": root, "min_occurrences": MINOCC, "files": len(files), "cells": cells}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESULTS_FANOUT_RENAME_%s.json" % TAG), "w"), indent=1)
cells.sort(key=lambda x: x["occurrences"])
print("white index s %.2f" % WHITE_S, "files held", len(files), "| cells", len(cells), "| exact cyan", sum(x["cyan_ok"] for x in cells), "blue", sum(x["blue_ok"] for x in cells))
for x in cells[::max(1, len(cells)//8)] + [cells[-1]]:
    print("%-28s occ %4d files %2d | bits C/B %8.1f | tokens C/B %8.1f | time C/B %6.2f" % (x["identifier"][:28], x["occurrences"], x["files_changed"],
          x["blue_bytes_min"] / x["cyan_bytes"], x["blue_tokens"] / x["cyan_tokens"], x["blue_fast_s"] / x["cyan_s"]))
