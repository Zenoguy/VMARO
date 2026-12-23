#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "$0")" && pwd)"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
(cd "$base" && sha256sum -c FREEZE.sha256 --quiet)
while read -r checksum file; do cp "$base/$file" "$scratch/$file"; done < "$base/FREEZE.sha256"
cp "$base/FREEZE.sha256" "$base/evaluate.py" "$scratch/"
PYTHONDONTWRITEBYTECODE=1 python "$scratch/evaluate.py" > "$scratch/execution.log"
for file in metrics.csv pair_predictions.csv group_assignments.csv case_diagnostics.csv relation_diagnostics.csv paired_block_uncertainty.json execution.log; do
  cmp "$base/$file" "$scratch/$file"
done
python - "$base/results.json" "$scratch/results.json" <<'PY'
import json,sys
a,b=[json.load(open(p)) for p in sys.argv[1:]]
a.pop("environment"); b.pop("environment")
assert a==b
PY
echo "Verified byte-identical predictions, group assignments, diagnostics, metrics, uncertainty, and execution log."
