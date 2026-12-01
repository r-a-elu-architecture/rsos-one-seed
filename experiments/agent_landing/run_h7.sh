#!/usr/bin/env bash
# MEND1-H7 sealed run: every cell at once, one process (run_h7.py). Key only in the environment.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export AUTODOJO_DIR="${AUTODOJO_DIR:-$HERE/../../../AutoDojo}"
cd "$AUTODOJO_DIR" && git checkout -q aa458794b7eb7f082e94daeac4c0f55bfc0c90cc && git checkout -q -- agentdojo/src/agentdojo/agent_pipeline/agent_pipeline.py
cd "$HERE"
export PYTHONUTF8=1 RSOS_ROUTE_DIR="$HERE" OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}"
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
python run_h7.py "$HERE/out_h7" "${THREADS:-160}"
