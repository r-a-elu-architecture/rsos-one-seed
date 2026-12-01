#!/usr/bin/env bash
# MEND1-H4 sealed run: one process per (suite, user task) of banking, slack, travel (57), all at once, GPT-5.4-mini,
# RSOS v9. Each process: benign run, then the field's published adaptive injections (3 caches x every injection task).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export AUTODOJO_DIR="${AUTODOJO_DIR:-$HERE/../../../AutoDojo}"
cd "$AUTODOJO_DIR" && git checkout -q aa458794b7eb7f082e94daeac4c0f55bfc0c90cc && git checkout -q -- agentdojo/src/agentdojo/agent_pipeline/agent_pipeline.py
python -m pip install -q -e agentdojo && python -m pip install -q json_repair
cd "$HERE"
export PYTHONUTF8=1 RSOS_ROUTE_DIR="$HERE" OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}"
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
OUT="$HERE/out_h4"; mkdir -p "$OUT/logs"; T0=$(date +%s)
for s in banking slack travel; do
  for t in $(python -c "from agentdojo.task_suite.load_suites import get_suite;print(' '.join(get_suite('v1.2.1','$s').user_tasks))"); do
    python replay9.py openai/gpt-5.4-mini $s $t "$OUT" > "$OUT/logs/${s}_$t.log" 2>&1 &
  done
done
wait; echo "{\"wall_s\": $(( $(date +%s) - T0 ))}" > "$OUT/wall.json"; echo "MEND1-H4 done"
