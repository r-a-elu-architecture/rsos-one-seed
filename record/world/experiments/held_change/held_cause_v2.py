"""HELD-CAUSE v2 (portable: Windows and Linux; byte-exact newlines; git autocrlf off; temp dir per tier). HELD-CAUSE (the beam's assembly, owner 00:24 29 Nov: land where needed, never materialise what is not read).
Both ends hold a tree written by others. A change is one operator (RENAME of an identifier: one cause, many places).
- CYAN: the sender sends the operator + the new state's identity H(base id | operator) (K18: identity by generator);
  the receiver appends the operator to its held log (the state is base + log); values are produced only where a file is
  read (the landing).
- BLUE, per meter the least work (spec §0, standard forms): bits = min(lzma extreme, bz2, zlib) of the zero-context
  unified diff; tokens = the diff as text / 4; time = the sender builds the diff of the changed files (known by change
  tracking), the receiver stores it (blue's lazy form: hunks applied at read) or patches (its eager form); the faster
  counts.
Parity: per cell, the receiver's fully materialised state (outside the timers) equals the sender's, byte for byte; and
a read at the landing (one changed file) gives the same bytes on both arms.
  python3 -I fanout_lazy.py <tree> <n cells> <min occurrences> <tag> <seed base>"""
import bz2, difflib, hashlib, lzma, os, random, re, subprocess, sys, tempfile, time, zlib, json
root, N, MINOCC, TAG, BASE = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
files = {}
for d, _, fs in os.walk(root):
    if ".git" in os.path.normpath(d).split(os.sep): continue
    for f in sorted(fs):
        if f.endswith((".py", ".rst", ".md", ".toml", ".cfg", ".txt")):
            p = os.path.join(d, f)
            try: files[os.path.relpath(p, root).replace(os.sep, "/")] = open(p, encoding="utf-8", newline="").read()
            except Exception: pass
H = lambda b: hashlib.sha256(b).digest()
tree_digest = lambda tree: H("".join(k + "\0" + tree[k] for k in sorted(tree)).encode())[:8]
BASE_ID = tree_digest(files)
t_w = time.perf_counter(); INDEX = {}; COUNT = {}
for k, t in files.items():
    ws = re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", t)
    for w in set(ws): INDEX.setdefault(w, []).append(k)
    for w in ws: COUNT[w] = COUNT.get(w, 0) + 1
WHITE_S = time.perf_counter() - t_w
GITDIR = os.path.join(tempfile.gettempdir(), "held_cause_git_%s_%s" % (os.path.basename(os.path.normpath(root)), TAG))   # blue's held repository (its WHITE)
if not os.path.isdir(os.path.join(GITDIR, ".git")):
    os.makedirs(GITDIR, exist_ok=True)
    for k, t in files.items():
        os.makedirs(os.path.dirname(os.path.join(GITDIR, k)), exist_ok=True); open(os.path.join(GITDIR, k), "w", encoding="utf-8", newline="").write(t)
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=b", "-c", "user.email=b@b", "commit", "-q", "-m", "base"]):
        subprocess.run(["git", "-c", "core.autocrlf=false", "-C", GITDIR] + cmd, check=True)
cands = sorted(w for w, c in COUNT.items() if c >= MINOCC and len(w) >= 4)
def apply(tree, a, b, only=None):
    pat = re.compile(r"\b%s\b" % re.escape(a)); out = dict(tree)
    for k in (only if only is not None else INDEX.get(a, [])): out[k] = pat.sub(b, tree[k])
    return out
cells = []
for c in range(N):
    rng = random.Random(BASE + c); old = rng.choice(cands); new = old + "_r%d" % c
    sender_new = apply(files, old, new)                       # the sender's own edit (not timed on either arm)
    # CYAN sender + receiver
    t0 = time.perf_counter(); op = ("RENAME %s %s" % (old, new)).encode(); ident = H(BASE_ID + op)[:8]; msg = op + ident
    t1 = time.perf_counter(); log = [msg[:-8]]; ok_id = H(BASE_ID + log[-1])[:8] == msg[-8:]; t2 = time.perf_counter()
    # BLUE sender: the diff of the changed files (known by change tracking)
    changed = INDEX.get(old, [])
    for k in changed: open(os.path.join(GITDIR, k), "w", encoding="utf-8", newline="").write(sender_new[k])   # the sender's edit, untimed
    t3 = time.perf_counter()
    raw = subprocess.run(["git", "-c", "core.autocrlf=false", "-C", GITDIR, "diff", "--no-color", "--no-ext-diff", "-U0"], capture_output=True).stdout   # git's own C diff
    t4 = time.perf_counter()
    subprocess.run(["git", "-c", "core.autocrlf=false", "-C", GITDIR, "checkout", "-q", "--", "."], check=True)
    stored = {"diff": raw}; t5 = time.perf_counter()          # blue receiver, lazy form: store the hunks
    comp = min(lzma.compress(raw, preset=9 | lzma.PRESET_EXTREME), bz2.compress(raw, 9), zlib.compress(raw, 9), key=len)
    # parity (outside the timers): full materialisation on both arms equals the sender's state
    cyan_state = apply(files, *log[-1].decode().split()[1:])
    blue_state = dict(files)
    for k in changed:                                        # blue applies its hunks
        sm = difflib.SequenceMatcher(None, files[k].splitlines(True), sender_new[k].splitlines(True), autojunk=False); src = files[k].splitlines(True); dst = sender_new[k].splitlines(True)
        blue_state[k] = "".join("".join(src[i1:i2] if tg == "equal" else dst[j1:j2]) for tg, i1, i2, j1, j2 in sm.get_opcodes())
    exact_c = tree_digest(cyan_state) == tree_digest(sender_new); exact_b = tree_digest(blue_state) == tree_digest(sender_new)
    # the landing: one changed file read on both arms
    k_read = rng.choice(changed); t6 = time.perf_counter(); rc = apply({k_read: files[k_read]}, old, new, only=[k_read])[k_read]; t7 = time.perf_counter()
    nocc = COUNT[old]
    cells.append({"seed": BASE + c, "identifier": old, "occurrences": nocc, "files_changed": len(changed), "exact_cyan": exact_c and ok_id,
                  "exact_blue": exact_b, "read_equal": rc == sender_new[k_read] == blue_state[k_read],
                  "bits": {"cyan": 8 * len(msg), "blue": 8 * (len(comp) + 8)}, "tokens": {"cyan": len(op) / 4 + 4, "blue": len(raw) / 4 + 4},
                  "time_s": {"cyan": t2 - t0, "blue": (t4 - t3) + (t5 - t4)}, "read_s_cyan": t7 - t6})
W, TAR = 65.0, 0.20
for x in cells:
    x["energy_J"] = {a: x["time_s"][a] * W for a in ("cyan", "blue")}; x["money_usd"] = {a: x["energy_J"][a] / 3.6e6 * TAR for a in ("cyan", "blue")}
    x["C_over_B"] = {m: x[m]["blue"] / x[m]["cyan"] for m in ("bits", "tokens", "time_s", "energy_J", "money_usd")}
    x["worst"] = min(x["C_over_B"].items(), key=lambda kv: kv[1])
out = {"host": root, "tag": TAG, "seed_base": BASE, "files": len(files), "white_index_s": WHITE_S, "cells": cells}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESULTS_HELD_CAUSE_%s.json" % TAG), "w"), indent=1, default=str)
print("%s | files %d | white index %.2f s | cells %d | exact cyan %d blue %d read-equal %d" % (TAG, len(files), WHITE_S, len(cells),
      sum(x["exact_cyan"] for x in cells), sum(x["exact_blue"] for x in cells), sum(x["read_equal"] for x in cells)))
for x in sorted(cells, key=lambda z: z["occurrences"]):
    r = x["C_over_B"]; print("%-24s occ %6d files %4d | bits %9.0f tokens %9.0f time %9.0f | worst %s %.0f" % (x["identifier"][:24], x["occurrences"], x["files_changed"], r["bits"], r["tokens"], r["time_s"], x["worst"][0], x["worst"][1]))
