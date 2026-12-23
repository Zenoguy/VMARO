# Frozen Crossref evaluation artifacts

Read FINAL_REPORT.md for the complete methods, results, caveats and figures. eligibility.md records the pre-run scope decisions and evidence.

## Files

- eligibility_ledger.csv: all 81 original discovery decisions and exclusions.
- scored_pairs.csv: 64 frozen eligible pair labels, case IDs, work components and dependency blocks.
- records.json: 104 deduplicated DOI records' field-source provenance.
- original_inputs.json and masked_inputs.json: paired exact case payloads.
- source_provenance.json: original source checksums.
- FREEZE.sha256: pre-execution freeze checksums.
- pinned_matcher.py: verbatim matcher from e26567f.
- evaluate.py: offline execution and block bootstrap.
- pair_predictions.csv, group_assignments.csv, case_diagnostics.csv, relation_diagnostics.csv: complete execution trace.
- metrics.csv, results.json, paired_block_uncertainty.json: numerical outputs.
- publication_tables.tex: publication-ready table source.
- figure1–figure3: vector PDF, SVG and 300-DPI PNG.
- source_records/: exact preserved source decision workbooks, manifests, provenance, original protocol/design and the two pre-existing metadata snapshot archives. The original SHA-256 manifests refer to their full original discovery directories.
- SHA256SUMS: final package checksum manifest.

## Reproduction

Use Python 3.11.9 and requests 2.34.2. The matcher execution imports requests but makes no HTTP requests. The frozen data contain no API secrets or environment configuration. On a copy of this directory, verify all files with `sha256sum -c SHA256SUMS`. Run `bash reproduce.sh` to reproduce results from the exact frozen payloads in a temporary directory and compare all outputs byte-for-byte (the platform string is excluded from byte equality for results.json). The script retains output files in the original directory.

To rebuild the freeze from the full VMARO workspace, the original Round 1 and Round 2 manifests, raw snapshots, review workbooks and source provenance must be available in their preserved cache paths. The freeze script intentionally refuses to overwrite an existing freeze. Use a fresh directory at the same workspace depth and copy freeze.py and eligibility.md into it before running `python freeze.py` with openpyxl 3.1.5. The script verifies original manifests and pinned production source before creating the exact evaluation input.

To regenerate figures, install/use Matplotlib 3.11.2 and NumPy with the plotting environment, then execute `python plot_results.py`. Figure files are the original generated outputs.
