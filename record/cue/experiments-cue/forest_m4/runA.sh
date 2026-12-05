#!/bin/bash
# FOREST-M4 part A, the sealed run: every step one process under timeout 120, at most 4 at once (one per core). $0, no network.
cd "$(dirname "$0")"; PY="${RSOS_PY:-python3}"; T="timeout ${RSOS_STEP_TIMEOUT:-120} $PY m4a.py"
rm -rf out_a; mkdir -p out_a; LOG=out_a/RUN_A.log; date -u +"start %F %T UTC" > $LOG
for s in banking slack travel; do $T oracle $s 2>/dev/null | tail -1 >> $LOG; done; $T oracle workspace 2>/dev/null | tail -1 >> $LOG
for s in banking slack travel; do $T sym $s 2>/dev/null | tail -1 >> $LOG; done
for k in 0 1 2 3; do L=""; for i in $(seq $((k*10)) $((k*10+9))); do L="$L user_task_$i"; done; $T sym workspace $L 2>/dev/null | tail -1 >> $LOG; done
for s in banking slack travel workspace; do $T witness $s 2>/dev/null | tail -1 >> $LOG; done
$T p14 2>/dev/null | tail -1 >> $LOG
jobs_list() {
  for i in 1 2 3 4; do echo "banking 25000 $((100+i))"; echo "slack 25000 $((200+i))"; done
  for i in $(seq 1 10); do echo "travel 10000 $((300+i))"; done
  for i in $(seq 1 20); do echo "workspace 5000 $((400+i))"; done
}
jobs_list | xargs -P 4 -L 1 bash -c "$T rand \$0 \$1 \$2 2>/dev/null | tail -1 >> $LOG"
$T summary 2>/dev/null > out_a/SUMMARY_STDOUT.txt; date -u +"end %F %T UTC" >> $LOG
