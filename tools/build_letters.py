#!/usr/bin/env python3
"""Seed v2 letters: every C-# and M-001 as a seed letter (seal file hash -> results file hash).

Reads the claim register's seal and results commits, lists the SEAL_*/RESULTS_* files each commit added or changed,
and writes letters/LETTERS.json with the sha256 of each file as it stands in that commit. Read only: it uses
`git show` and never checks out or writes to any branch. Run from a clone of RSOS-Multimodal-World with the branches
acct/opus55-02dec-1858, acct/opus55-soup3 and cue-framework fetched (history back to 20 Nov 2026).

    python3 experiments/launch/seed_v2/tools/build_letters.py
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
OUT = Path(__file__).resolve().parents[1] / "letters" / "LETTERS.json"
PAT = re.compile(r"(^|/)(SEAL|RESULTS)_[^/]*\.(md|txt|json)$")


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True)


def files_of(commit):
    """Every file the commit added or changed (deleted files excluded); corpus/ counted, never hashed into a letter."""
    r = git("show", "--name-only", "--diff-filter=AMR", "--format=", commit)
    if r.returncode:
        return None
    return sorted(f for f in r.stdout.decode().split("\n") if f)


def blob_shas(commit, paths):
    """sha256 of each file's bytes in that commit, one `git cat-file --batch` pass."""
    if not paths:
        return {}
    req = "".join(f"{commit}:{p}\n" for p in paths).encode()
    out = subprocess.run(["git", "-C", str(ROOT), "cat-file", "--batch"], input=req, capture_output=True).stdout
    res, i = {}, 0
    for p in paths:
        j = out.index(b"\n", i)
        head = out[i:j].split()
        if head[-1] == b"missing":
            res[p], i = None, j + 1
            continue
        n = int(head[2])
        res[p] = hashlib.sha256(out[j + 1:j + 1 + n]).hexdigest()
        i = j + 1 + n + 1
    return res


def digest(pairs):
    """Letter side hash: sha256 over the sorted lines '<sha256>  <path>' (sha256sum format)."""
    return hashlib.sha256("".join(f"{h}  {p}\n" for p, h in sorted(pairs)).encode()).hexdigest()


def parse_register():
    rows = []
    for line in (ROOT / "CLAIM_REGISTER.md").read_text().splitlines():
        m = re.match(r"\|\s*\[([CM]-\d+)\]\s*(correction[^|]*)?\|(.*)", line)
        if not m:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cid = "RSOS-W/" + m.group(1) + (" correction" if m.group(2) else "")
        seals, results = cells[-2], cells[-1]
        hexes = lambda s: re.findall(r"\b[0-9a-f]{7,40}\b", re.sub(r"\(OTS [0-9a-f]+\)", "", s))
        rows.append({"id": cid, "claim": cells[1][:240], "seal_commits": hexes(seals), "results_commits": hexes(results),
                     "ots_commits": re.findall(r"OTS ([0-9a-f]{7,40})", seals), "register": "CLAIM_REGISTER.md"})
    return rows


# Register entries that are a file's sha256 and whose seal commit is no longer reachable from a fetched branch tip.
# Each is checked by content below (the file's bytes in that commit must hash to the entry).
KNOWN_SEAL_COMMITS = {"8f7d8d82": ("1090ded2", "experiments/mend1h/SEAL_MEND1P5.md")}


def resolve_file_hash(h):
    if h in KNOWN_SEAL_COMMITS:
        c, path = KNOWN_SEAL_COMMITS[h]
        r = git("show", f"{c}:{path}")
        if r.returncode == 0 and hashlib.sha256(r.stdout).hexdigest().startswith(h):
            return c, path

    """A register entry that is not a commit may be a file's sha256 prefix (MANIFEST_*.sha256): return the commit that
    added that file, and note it."""
    r = git("grep", "-h", f"^{h}", "HEAD", "--", "*MANIFEST*.sha256")
    for line in r.stdout.decode().splitlines():
        path = line.split(None, 1)[1].split(":", 1)[-1].strip()
        best = None
        for c in git("log", "--all", "--format=%h", "--", path).stdout.decode().split():
            r = git("show", f"{c}:{path}")
            if r.returncode or not hashlib.sha256(r.stdout).hexdigest().startswith(h):
                continue
            n = len(git("show", "--name-only", "--format=", c).stdout.decode().split())
            if best is None or n < best[1]:
                best = (c, n)                             # the commit that wrote these bytes and the fewest other files
        c = best[0] if best else ""
        if c:
            return c, path
    return None, None


def side(commits):
    out = []
    for c in commits:
        fs = files_of(c)
        note = None
        if fs is None:
            c2, path = resolve_file_hash(c)
            if c2:
                note = f"register entry {c} is the sha256 of {path} (MANIFEST); the commit holding those bytes is {c2}"
                c, fs = c2, files_of(c2)
        if fs is None:
            out.append({"commit": c, "resolved": False})
            continue
        public = [f for f in fs if not f.startswith(("corpus/", "road/"))]
        h = blob_shas(c, public)
        out.append({"commit": c, "resolved": True, **({"note": note} if note else {}), "files_hashed": len(public),
                    "files_private_not_hashed": len(fs) - len(public), "digest": digest(h.items()),
                    "named": [{"path": f, "sha256": h[f]} for f in public if PAT.search(f)]})
    return out


CUE_REF = "origin/cue-framework"
CUE_REGISTER = "map-cue/CLAIM_REGISTER_CUE.md"
EV = re.compile(r"([\w./-]*(SEAL|RESULTS)_[\w.-]+\.md)\s*\((this commit|[0-9a-f]{7,40})\)")


def parse_cue_register():
    """The cue-framework register (its own C-# series and M-001). Evidence is 'path (commit)'; '(this commit)' is the
    commit that added that file. A bare file name inherits the folder of the path before it."""
    text = git("show", f"{CUE_REF}:{CUE_REGISTER}").stdout.decode()
    rows = []
    for line in text.splitlines():
        m = re.match(r"\|\s*\[([CM]-\d+)\]", line)
        if not m:
            continue
        seal, res, folder = [], [], ""
        for path, kind, c in EV.findall(line):
            if "/" in path:
                folder = path.rsplit("/", 1)[0]
            else:
                path = f"{folder}/{path}"
            if c == "this commit":
                c = git("log", CUE_REF, "--diff-filter=A", "--format=%h", "-1", "--", path).stdout.decode().strip() or path
            (seal if kind == "SEAL" else res).append(c)
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        rows.append({"id": "RSOS-Q/" + m.group(1), "claim": cells[1][:240], "seal_commits": seal, "results_commits": res,
                     "ots_commits": [], "register": f"{CUE_REF}:{CUE_REGISTER}"})
    return rows


def main():
    letters = []
    for r in parse_register() + parse_cue_register():
        r["seal"] = side(r.pop("seal_commits"))
        r["results"] = side(r.pop("results_commits"))
        ok = lambda xs: [x["digest"] for x in xs if x["resolved"]]
        r["letter"] = {"in": digest([(str(i), d) for i, d in enumerate(ok(r["seal"]))]) if ok(r["seal"]) else None,
                       "out": digest([(str(i), d) for i, d in enumerate(ok(r["results"]))]) if ok(r["results"]) else None}
        letters.append(r)
    unresolved = sorted({s["commit"] for L in letters for s in L["seal"] + L["results"] if not s["resolved"]})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": ["CLAIM_REGISTER.md", f"{CUE_REF}:{CUE_REGISTER}"],
                              "note": "Two registers number their claims independently; published ids are RSOS-W/ (CLAIM_REGISTER.md) and RSOS-Q/ (cue-framework register) (owner decision, 4 Dec 18:35).",
                              "letters": letters, "unresolved_commits": unresolved},
                              indent=1, ensure_ascii=False) + "\n")
    print(f"{len(letters)} letters -> {OUT.relative_to(ROOT)}; unresolved commits: {unresolved or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
