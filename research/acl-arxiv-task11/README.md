# VMARO Task 11 — final ACL/arXiv expanded evaluation

The author approved the reconciled 48-candidate recommendation collection. The freeze includes 25 additional paired works and 11 additional singleton works; 12 candidates are held out. The original cohort remains separately frozen. All processing is offline and the production matcher sources are unmodified.

## Reproduce

Use Python 3.14.10 with the versions recorded in environment.json (requests, matplotlib and reportlab). The matcher copies retain the original source checksums. Source and prior labels are in the Task 10 evidence archive and prior baseline input; no network access is needed.

1. Extract the ZIP and enter its root.
2. Verify file checksums with `sha256sum -c SHA256SUMS`.
3. Run `python freeze.py`.
4. Run `python evaluate.py` (1,000 paired intake and 1,000 order-stability replays per scope and mode; runtime may be several minutes).
5. Run `python analyze.py`.
6. Run `python publication_tables.py` and `python report.py`.
7. Run `python verify.py` to check the approved freeze and output invariants.

The freeze script enforces matching recommendation and original-inventory checksums and the logged approval. The evaluation script verifies the approved input hashes and both pinned matcher hashes. The analysis script checks fresh original results against the archived results before creating publication outputs. Repeat execution may regenerate file metadata or PDF metadata, and deterministic numeric result tables should agree exactly.

## Contents

- `author_approval_record.json`, `approval.json`, `recommendations.csv`, `adjudication_ledger.csv`, `reconciliation.json` — approval scope, recommended and accepted labels and their provenance.
- `original_frozen_input.csv`, `original.csv`, `expanded.csv`, `disjointness_screen.csv` — frozen inputs and work disjointness.
- `task10_evidence_bundle.zip` — archived candidate evidence and previous collection protocol; held candidates remain in provenance only.
- `original_matcher.py`, `revised_matcher.py`, `historical_evaluate.py`, `original_archived_results.json` — pinned unchanged source copies and original results.
- `scope_counts.csv`, `pair_metrics.csv`, `pair_predictions.csv`, `group_assignments.csv` — separate direct and pooled results, cross-source and within-source comparison evidence.
- `cap_trials.csv`, `cap_summary.csv`, `paired_intake.csv`, `order_stability.csv` — trial-level intake and stability under both DOI modes.
- `paired_work_uncertainty.csv`, `baseline_reproduction_checks.csv` — paired work-level uncertainty and baseline fidelity verification.
- `publication_pair_table.csv`, `publication_intake_table.csv`, `publication_tables.tex`, `figure*.pdf/svg/png` and `FINAL_REPORT.pdf/md` — publication materials. The CSV tables and figures are generated from the executed datasets.
