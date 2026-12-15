#!/usr/bin/env python3
"""Redacted reading edition: prove every file is the sealed original or a declared redaction of it.

1. ORIGINAL_SHA256SUMS hashes to the root in REDACTION_MANIFEST.json (the same root is held with the sealed original).
2. Every file of this edition either has its original sha256, or is listed in the manifest with that original sha256
   and its current (redacted) sha256.
3. Every hash pin anywhere in the edition (SEAL_* lists, code pins, record/SHA256SUMS.original) that names a redacted
   file's original hash still resolves: the manifest maps it to the file now in the tree.
Optional: --sealed DIR checks a checkout of the sealed original byte-for-byte against ORIGINAL_SHA256SUMS.
Standard library only; exit 0 only if every check passed.
"""
import hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
orig = {l.rstrip("\n").split("  ", 1)[1]: l.split("  ", 1)[0] for l in open(os.path.join(HERE, "ORIGINAL_SHA256SUMS"))}
man = json.load(open(os.path.join(HERE, "REDACTION_MANIFEST.json"))); ch = {m["path"]: m for m in man["files"]}
ok = True
def rep(name, good, detail):
    global ok; ok &= good; print(("PASS  " if good else "FAIL  ") + name + ": " + detail)
root = sha(os.path.join(HERE, "ORIGINAL_SHA256SUMS"))
rep("1 original root", root == man["original_root_sha256"], f"{root} (commit {man['original_commit']})")
same = red = bad = 0; extra = []
for p, h in orig.items():
    f = os.path.join(ROOT, p)
    if not os.path.isfile(f): bad += 1; continue
    g = sha(f)
    if p in ch: red += 1; bad += not (ch[p]["original_sha256"] == h and ch[p]["redacted_sha256"] == g)
    else: same += 1; bad += g != h
rep("2 every file original or declared redaction", bad == 0, f"{same} byte-identical, {red} redacted, {bad} unexplained of {len(orig)}")
byorig = {m["original_sha256"]: m for m in man["files"]}; pins = res = 0
HX = re.compile(r"\b[0-9a-f]{64}\b")
for d, _, fs in os.walk(ROOT):
    if d.startswith(HERE) or "/.git" in d: continue
    for n in fs:
        try: t = open(os.path.join(d, n), encoding="utf-8", errors="ignore").read()
        except OSError: continue
        for h in set(HX.findall(t)):
            if h in byorig:
                pins += 1; res += os.path.isfile(os.path.join(ROOT, byorig[h]["path"])) and sha(os.path.join(ROOT, byorig[h]["path"])) == byorig[h]["redacted_sha256"]
rep("3 seal pins to redacted files resolve through the manifest", pins == res, f"{res}/{pins} pins")
if "--sealed" in sys.argv:
    s = sys.argv[sys.argv.index("--sealed") + 1]; b = sum(sha(os.path.join(s, p)) != h for p, h in orig.items())
    rep("sealed original byte-identical to its commitments", b == 0, f"{len(orig) - b}/{len(orig)}")
print("ALL PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
