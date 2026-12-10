#!/bin/sh
# The fresh code tree's record (run inside WSL Ubuntu): its Debian package and version, Python's version, every file's sha256.
P=$(dpkg -S /usr/lib/python3.14/os.py | cut -d: -f1)
V=$(dpkg-query -W -f='${Version}' "$P")
PY=$(python3 -c 'import sys; print(sys.version.split()[0])')
cd /mnt/f/FROM_CLAUDE/RSOS-Multimodal-World/experiments/letter1 && python3 -I tree_manifest.py /usr/lib/python3.14 "Ubuntu (WSL) $P $V, Python $PY" TREE_MANIFEST_py314.json
