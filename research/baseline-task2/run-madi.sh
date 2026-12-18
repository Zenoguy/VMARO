#!/usr/bin/env bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
PIN="$D/source/revised"
export GIT_DIR="$D/source/history.git"
PY="$D/venv/bin/python"
export PYTHONPATH="$PIN" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$PIN"
"$PY" "$D/check_inputs.py"
"$PY" "$D/check_madi.py"
"$PY" scripts/madi_fuzzy_grouping.py "$D/inputs/cora" "$D/inputs/madi" > "$D/logs/madi-full.log" 2>&1
"$PY" "$D/redirect_madi_outputs.py" "$D/archive/investigator/madi_clusters.py" "$D/inputs/cora" "$D/inputs/madi" "$D/outputs/madi-pairs" > "$D/logs/madi-clusters.log" 2>&1
"$PY" "$D/explain_cora_fp.py"
