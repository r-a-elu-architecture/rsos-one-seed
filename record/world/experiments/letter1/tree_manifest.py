"""The fresh code tree's record, written before the seal: its version and the sha256 of every file row09_letter.py's walk reads
(the same walk: .py .rst .md .toml .cfg .txt, read as UTF-8 with newline=""; unreadable files skipped, as there).
  python3 tree_manifest.py <tree> <version text> <out json>"""
import hashlib, json, os, sys
root, version, out = sys.argv[1], sys.argv[2], sys.argv[3]
files = {}
for d, _, fs in os.walk(root):
    for f in sorted(fs):
        if f.endswith((".py", ".rst", ".md", ".toml", ".cfg", ".txt")):
            p = os.path.join(d, f)
            try: files[os.path.relpath(p, root)] = hashlib.sha256(open(p, encoding="utf-8", newline="").read().encode("utf-8")).hexdigest()
            except Exception: pass
json.dump({"tree": root, "version": version, "files": files}, open(out, "w"), indent=1, sort_keys=True)
print(len(files), "files")
