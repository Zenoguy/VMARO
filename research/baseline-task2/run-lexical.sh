#!/usr/bin/env bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
R="$D/archive/paper/reproduction"
C="$D/inputs/cora"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$D/venv/bin/python" "$R/compare.py" --repo "$D/source/original" --cora-records "$C/cora.csv" --cora-matches "$C/cora_gt.csv" --output "$D/outputs/lexical" > "$D/logs/lexical.log" 2>&1
"$D/venv/bin/python" "$R/runtime.py" --repo "$D/source/original" --cora-records "$C/cora.csv" --output "$D/outputs/runtime" > "$D/logs/runtime.log" 2>&1
