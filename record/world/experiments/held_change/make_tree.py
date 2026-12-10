"""Copy the .py files of a source tree (written by others) into a held tree, without test folders, idlelib and
site-packages: the hosts of HELD-CAUSE.  python make_tree.py <source> <target>"""
import os, shutil, sys
src, dst = sys.argv[1], sys.argv[2]; skip = {"test", "tests", "testing", "idlelib", "site-packages", "__pycache__", ".git"}
n = 0
for d, dirs, fs in os.walk(src):
    dirs[:] = [x for x in dirs if x not in skip]
    for f in fs:
        if f.endswith(".py"):
            p = os.path.join(d, f); q = os.path.join(dst, os.path.relpath(p, src))
            if os.path.getsize(p) > 2_000_000: continue
            os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(p, q); n += 1
print("copied", n, "files to", dst)
