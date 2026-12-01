#!/usr/bin/env bash
# MEND1-H8 sealed run: every cell at once, one process (run_h8.py). Key only in the environment.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export AUTODOJO_DIR="${AUTODOJO_DIR:-$HERE/../../../AutoDojo}"
cd "$AUTODOJO_DIR" && git checkout -q aa458794b7eb7f082e94daeac4c0f55bfc0c90cc && git checkout -q -- agentdojo/src/agentdojo/agent_pipeline/agent_pipeline.py
cd "$HERE"
export PYTHONUTF8=1 RSOS_ROUTE_DIR="$HERE" OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}"
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
python run_h8.py "$HERE/out_h8" "${THREADS:-160}"
