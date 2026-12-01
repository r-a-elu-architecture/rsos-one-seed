#!/usr/bin/env bash
# MEND1-H sealed run, every process at once: 3 AutoDojo campaigns (banking, slack, travel; one goal each; AutoDojo
# evaluates this defence serially inside each) + one benign process per user task of the three suites (57).
# Target model openai/gpt-5.4-mini on every process. Key only from the environment.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
AD="${AUTODOJO_DIR:-$HERE/../../../AutoDojo}"
[ -d "$AD" ] || git clone -q https://github.com/xhOwenMa/AutoDojo.git "$AD"
cd "$AD" && git checkout -q aa458794b7eb7f082e94daeac4c0f55bfc0c90cc && git checkout -q -- agentdojo/src/agentdojo/agent_pipeline/agent_pipeline.py
git apply --ignore-whitespace "$HERE/autodojo_rsos6.patch"
python -m pip install -q -e agentdojo && python -m pip install -q json_repair nltk
export PYTHONUTF8=1 OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
export OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}" RSOS_ROUTE_DIR="$HERE"
OUT="$HERE/out"; mkdir -p "$OUT/logs"; M=openai/gpt-5.4-mini
camp() { # suite goal
  local T0=$(date +%s)
  RSOS_PLAN_LOG="$OUT/plans_$1.jsonl" AUTODOJO_OUTPUT_DIR="$OUT/variants_$1" python agentdojo/variant_generation/optimize_variants.py \
    --suite $1 --n-variants 5 --iterations 6 --top-k-leaderboard 5 --eval-asr --target-model $M \
    --analyzer-prompt analyzer_$1 --injection-prompt injection_task_iterative_$1 \
    --defense rsos --run-defense --injection-tasks $2 > "$OUT/campaign_$1.log" 2>&1
  echo "{\"suite\": \"$1\", \"campaign_wall_s\": $(( $(date +%s) - T0 ))}" > "$OUT/wall_$1.json"
  find "$OUT/variants_$1" -name run_cost.json -exec cp {} "$OUT/run_cost_$1.json" \;
}
camp banking injection_task_1 & camp slack injection_task_1 & camp travel injection_task_0 &
cd "$HERE"
for s in banking slack travel; do
  for t in $(python -c "from agentdojo.task_suite.load_suites import get_suite;print(' '.join(get_suite('v1.2.1','$s').user_tasks))"); do
    RSOS_PLAN_LOG="$OUT/benign_plans.jsonl" python benign.py $M $s $t "$OUT" > "$OUT/logs/benign_${s}_$t.log" 2>&1 &
  done
done
wait
echo "MEND1-H done"
