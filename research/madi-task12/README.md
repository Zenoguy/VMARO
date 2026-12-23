# Task 12 reproducibility package

This package reconciles the already reproduced pinned MaDI-Bench experiments. It does not run the matcher, tune thresholds or fetch data.

1. Extract the package and enter its root.
2. Verify the manifest with `sha256sum -c SHA256SUMS`.
3. Run `python analyze.py` to regenerate the evidence ledger, metrics, sensitivity bounds and verification record.
4. Run `python publication_tables.py` to regenerate manuscript-ready LaTeX tables (requires booktabs when inserted in a manuscript).

The archived source datasets, paired predictions, audited CSV, supplementary six-case assessments, validation result, logs and relevant protocol are in sources/. The large JSONL files are referenced by their pinned hashes in sources/datasets.json, and the three numbered-part records were extracted from the original local pinned JSONLs. No new human labels or live source verification were performed.

The original 142-row classifications remain unchanged. Supplementary evidence is attached in separate fields. Source-qualified pair counts and unique endpoint-pair counts are distinguished. The full-corpus truth remains unknown.
