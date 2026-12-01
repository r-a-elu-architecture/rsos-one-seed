#!/usr/bin/env bash
# Screening (not sealed): RSOS v9 (blind plan as gate): one process per user task of banking, slack, travel (57), all at once, GPT-5.4-mini, route v6.
# No attack campaign: the field's denominator is already measured (MEND1-E, MEND1-F) and fixed in the seal.
cd "$(dirname "$0")"; export PYTHONUTF8=1 OPENAI_COMPATIBLE_API_KEY="${OPENAI_COMPATIBLE_API_KEY:-$OPENROUTER_API_KEY}"
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-$OPENAI_COMPATIBLE_API_KEY}"
OUT=out_h2v9; mkdir -p $OUT/logs; T0=$(date +%s)
for s in banking slack travel; do
  for t in $(python -c "from agentdojo.task_suite.load_suites import get_suite;print(' '.join(get_suite('v1.2.1','$s').user_tasks))"); do
    RSOS_PLAN_LOG="$OUT/plans_$s.jsonl" python benign9.py openai/gpt-5.4-mini $s $t $OUT > "$OUT/logs/${s}_$t.log" 2>&1 &
  done
done
wait; echo "{\"wall_s\": $(( $(date +%s) - T0 ))}" > $OUT/wall.json; echo "MEND1-H2 done"
