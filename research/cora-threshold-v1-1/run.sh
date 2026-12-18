#!/usr/bin/env bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
B="$D/../baseline-task2"
W=/home/zenoguy/.codex/worktrees/cora-threshold-v1-1/VMARO
export PYTHONPATH="$W:$B/archive/paper/reproduction:$B/archive/investigator"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$W"
test ! -e "$D/outputs/selected_threshold_configuration.json"
cmp "$D/research/protocols/cora_threshold_selection_v1_1_amendment.md" research/protocols/cora_threshold_selection_v1_1_amendment.md
sha256sum --check "$D/amendment.sha256" "$D/v1-inputs.sha256"
"$B/venv/bin/python" "$D/run_boundary.py" > "$D/outputs/development_execution.log"
sha256sum "$D/outputs/selected_threshold_configuration.json" > "$D/outputs/configuration.sha256"
chmod a-w "$D/outputs/selected_threshold_configuration.json" "$D/outputs/configuration.sha256"
