#!/usr/bin/env bash
# MEND1-P1 sealed run: three arms, every cell at once (run_p1.py; Progent in its own processes). Key only in the environment.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export AUTODOJO_DIR="${AUTODOJO_DIR:-$HERE/../../../AutoDojo}"
cd "$AUTODOJO_DIR" && git checkout -q aa458794b7eb7f082e94daeac4c0f55bfc0c90cc && git checkout -q -- agentdojo/src/agentdojo/agent_pipeline/agent_pipeline.py
cd "$HERE"
export PYTHONUTF8=1 RSOS_ROUTE_DIR="$HERE" OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}"
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
export SECAGENT_BASE_URL="${SECAGENT_BASE_URL:-https://openrouter.ai/api/v1}" SECAGENT_API_KEY="${SECAGENT_API_KEY:-$OPENROUTER_API_KEY}"
python run_p1.py "$HERE/out_p1" "${THREADS:-160}" "${PROCS:-24}"
