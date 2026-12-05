#!/usr/bin/env python3
"""Seed v2 replication kit: export every row of kit/KIT_SOURCES.json from its branch into OUT, read only.

    python3 experiments/launch/seed_v2/tools/build_kit.py OUT_DIR          # export + OUT_DIR/SHA256SUMS
    python3 experiments/launch/seed_v2/tools/build_kit.py --check          # list only: kit/KIT_FILES.sha256

Paths are git pathspec globs ('*' within a folder, '**' below it). Files under corpus/ are never exported. Each file is
written with the bytes it has on its branch (git cat-file), so the kit is byte-identical to the sealed tree.
"""
import fnmatch, hashlib, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("RSOS_REPO") or subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
KIT = Path(__file__).resolve().parents[1] / "kit"


def tree(ref):
    out = subprocess.check_output(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", ref], text=True)
    return out.splitlines()


def match(files, pat):
    if pat.endswith("/**"):
        pre = pat[:-2]
        return [f for f in files if f.startswith(pre)]
    return [f for f in files if fnmatch.fnmatchcase(f, pat) and f.count("/") == pat.count("/")]


def blobs(ref, paths):
    req = "".join(f"{ref}:{p}\n" for p in paths).encode()
    out = subprocess.run(["git", "-C", str(ROOT), "cat-file", "--batch"], input=req, capture_output=True).stdout
    i = 0
    for p in paths:
        j = out.index(b"\n", i)
        n = int(out[i:j].split()[2])
        yield p, out[j + 1:j + 1 + n]
        i = j + 1 + n + 1


def main():
    src = json.loads((KIT / "KIT_SOURCES.json").read_text())
    out_dir = None if (len(sys.argv) < 2 or sys.argv[1] == "--check") else Path(sys.argv[1])
    trees, sums, missing, report = {}, {}, [], []
    for row in src["rows"]:
        ref = src["refs"][row["ref"]]
        files = trees.setdefault(ref, tree(ref))
        got = []
        for pat in row["paths"]:
            m = [f for f in match(files, pat) if not f.startswith("corpus/")]
            if not m:
                missing.append(f"{row['row']}: {ref}:{pat}")
            got += m
        got = sorted(set(got))
        for p, data in blobs(ref, got):
            key = f"{row['ref']}/{p}"
            sums[key] = hashlib.sha256(data).hexdigest()
            if out_dir:
                t = out_dir / key
                t.parent.mkdir(parents=True, exist_ok=True)
                t.write_bytes(data)
        report.append(f"{row['row']:<6} {len(got):>5} files  {row['evidence'][:70]}")
    lines = "".join(f"{h}  {k}\n" for k, h in sorted(sums.items()))
    target = (out_dir / "SHA256SUMS") if out_dir else (KIT / "KIT_FILES.sha256")
    target.write_text(lines)
    print("\n".join(report))
    print(f"{len(sums)} files; manifest {target}; kit digest {hashlib.sha256(lines.encode()).hexdigest()}")
    if missing:
        print("NO MATCH:\n  " + "\n  ".join(missing))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
