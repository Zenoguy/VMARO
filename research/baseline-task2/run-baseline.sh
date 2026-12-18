#!/usr/bin/env bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
PIN="$D/source/revised"
export GIT_DIR="$D/source/history.git"
PY="$D/venv/bin/python"
CORA="$D/inputs/cora"
E="$D/archive/investigator"
P="$D/archive/paper"
export PYTHONPATH="$PIN" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$PIN"
run() {
  local name="$1"
  shift
  "$@" > "$D/logs/$name.log" 2>&1
}
pids=()
queue() { run "$@" & pids+=("$!"); }
queue acl "$PY" "$D/validation/scripts/validate_new_matcher.py" --repo "$PIN"
queue ordering "$PY" "$D/validation/scripts/validate_order_stability.py" --repo "$PIN"
queue madi-audit "$PY" "$D/validation/scripts/validate_madi_audit.py" --repo "$PIN"
queue crossref "$PY" "$E/doi_ablation.py"
queue cora-replay "$PY" scripts/cora_replay.py "$CORA"
queue cora-fuzzy "$PY" scripts/cora_fuzzy_experiment.py "$CORA"
queue cora-affirmative "$PY" scripts/cora_affirmative_replay.py "$CORA"
queue cora-clusters "$PY" "$E/cora_clusters.py" "$CORA"
queue cora-lexical-clusters "$PY" "$E/cora_lexical_clusters.py" "$CORA"
queue cora-direct "$PY" "$P/new_evidence/scripts/cora_pairwise_review.py" "$CORA"
queue historical-acl "$PY" "$P/reproduction/evaluate.py" --repo "$D/source/original" --output "$D/outputs/historical-acl"
queue tests "$PY" -m unittest -q tests.test_multi_api_fetcher tests.test_cora_replay
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
