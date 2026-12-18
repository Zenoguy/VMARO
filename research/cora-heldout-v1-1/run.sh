#!/usr/bin/env bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
B="$D/../baseline-task2"
W=/home/zenoguy/.codex/worktrees/cora-threshold-v1-1/VMARO
export PYTHONPATH="$W:$B/archive/paper/reproduction:$B/archive/investigator"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$W"
test ! -e "$D/provenance.json"
"$B/venv/bin/python" "$D/run_evaluation.py" > "$D/execution.log" 2>&1
