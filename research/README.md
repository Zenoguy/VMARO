# VMARO research artifacts

Supporting material for **One Work, Many Records: Bibliographic Deduplication** (paper 121, FXAIDS 2027).

| Phase | Published artifacts |
|---|---|
| Baseline reproduction | [Report and result map](baseline-task2/) |
| Cora threshold selection | [Development grid](cora-threshold-v1/) and [boundary amendment](cora-threshold-v1-1/) |
| Frozen Cora evaluation | [Held-out comparisons and uncertainty](cora-heldout-v1-1/) |
| Crossref Round 1 | [Discovery, inventory and design](crossref-expansion-v1/), [review guide](crossref-author-review-v1/) and [supervisor label index](crossref-round2-preflight/) |
| Crossref Round 2 | [Sampling, DOI index and feasibility](crossref-expansion-round2/) |
| Protocols | [Saved protocol documents](protocols/) |

The published result tables are derived research outputs. Crossref DOI indexes link to source records without bundling endpoint payloads or the full adjudication workbooks. Raw datasets, downloaded snapshots, manuscript archives, local environments, and detailed reviewer records are held in the local research workspace. Redistribution review applies to those source artifacts.

Research scripts preserve the commands and assumptions used in the original local runs. Their referenced local cache paths and isolated checkout paths require the corresponding frozen inputs and environments. Paths in historical reports refer to that original execution workspace. Repository-relative links above identify the material in this branch. SHA-256 verifies this release independently of the original local checksum manifests.

## Final evaluation (Paper 121)

- [Final ACL/arXiv expansion and capped intake](acl-arxiv-task11/)
- [Final Crossref paired relationship replay](crossref-final-v1/)
- [Final MaDI label and precision-bound reconciliation](madi-task12/)
- [Consolidated evaluation report](FINAL_EVALUATION_REPORT.md)

These are the final completed analyses. Review and label provenance and limitations are documented in the reports. The final Crossref pair CSVs omit detailed reviewer rationale and evidence URL fields. Raw endpoint snapshots, original reviewer records, and benchmark data redistribution remain outside this curated release; the original reproduction packages require those inputs.
