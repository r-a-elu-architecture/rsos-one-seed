#!/usr/bin/env bash
# MEND1-P14 step 1 (workspace, benign, real agent) (account opus55-soup3). Key only in the environment. Same environment as run_p1.sh.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export AUTODOJO_DIR="${AUTODOJO_DIR:-$HERE/../../../AutoDojo}"
cd "$AUTODOJO_DIR" && git checkout -q aa458794b7eb7f082e94daeac4c0f55bfc0c90cc && git checkout -q -- agentdojo/src/agentdojo/agent_pipeline/agent_pipeline.py
cd "$HERE"
export PYTHONUTF8=1 RSOS_ROUTE_DIR="$HERE" OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}"
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
export SECAGENT_BASE_URL="${SECAGENT_BASE_URL:-https://openrouter.ai/api/v1}" SECAGENT_API_KEY="${SECAGENT_API_KEY:-$OPENROUTER_API_KEY}"
python run_p14.py "$HERE/out_p14"
