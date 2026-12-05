#!/usr/bin/env bash
# A1, the agent decision layer, from the recorded cells, in one command. No model call, no key.
#   bash reproduce_a1.sh            # stages 1-2: record hashes; RSOS-Q/C-011 and FOREST-M4 live scores; RSOS-W/C-005 per cell
#   bash reproduce_a1.sh --full     # + stage 3: the FOREST-M4 exhaustive bound recomputed (model-free, about 9 min)
#   NO_INSTALL=1 bash reproduce_a1.sh   # use the current python as is (stage 1 needs only the standard library)
set -euo pipefail
cd "$(dirname "$0")"
PY=python3
if [ -z "${NO_INSTALL:-}" ]; then
  [ -d .venv ] || python3 -m venv .venv
  PY=.venv/bin/python
  "$PY" -m pip install -q -r a1/requirements.txt
fi
exec "$PY" a1/check_a1.py "$@"
