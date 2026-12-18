# VMARO baseline reproduction

**Paper 121 · FXAIDS 2027 · One Work, Many Records**

The fresh baseline reproduced the paper's discrete results using frozen inputs and archived methods. All five MaDI files were recovered at the exact pinned revision and passed Git blob and label integrity checks. The Cora work split was materialized without editing the source records or labels. No thresholds or matching rules changed.

## Reproduction map

Values are fresh unless the table explicitly says archived. Exact rows, counts, cap distributions and provenance are in `result-map.csv`, `result-map.json` and the cited local output files.

| Paper result | Archived or manuscript value | Fresh execution and evidence |
|---|---|---|
| Table 1 production, venue DOI only | 23 TP / 0 FP / 1 FN, F1 .979 | 23 / 0 / 1, F1 .978723. `validation/results/new_matcher_acl_results.json` |
| Table 1 production, both distinct DOIs | 0 / 0 / 24, recall 0, precision undefined | 0 / 0 / 24. Precision null in the derived map. Raw validator JSON preserves its historical numeric guard. |
| Table 1 lexical baselines | Exact title 23/24, Jaccard 23/24, character TF-IDF 24/24 | Same TP counts and zero FP across the 624 cross-source pairs. `outputs/lexical/comparison_metrics.csv` |
| Fig. 2a cap and §5.1 ordering | Cap-20 19.753 vs 16.299, one pair pattern per condition | Cap 5/10/20 means 4.991/9.957/19.753 with venue DOI only and 4.808/9.137/16.299 with both. One pattern per condition across 1,000 permutations each. Revised validator JSONs and archived-protocol comparator output under `outputs/historical-acl/`. |
| Historical Cora matcher | 12,907 / 3,868 / 4,277, F1 .760152 | Same, including independent archival exact-title comparator. `logs/cora-replay.log`, `outputs/lexical/comparison_metrics.csv`. Intermediate matcher and ablation rows are in the replay log. |
| Table 2 Cora full grouped | Production .676 and hybrid .743, B³ .751 and .815, 303 and 197 groups | Same at paper precision. Production 10,563 / 3,494 / 6,621. Hybrid 12,623 / 4,191 / 4,561. `logs/cora-clusters.log` |
| Table 2 Cora development | Production .703 and hybrid .784, B³ .768 and .839, 182 and 112 groups | Same. Production 7,199 / 1,722 / 4,373. Hybrid 8,748 / 1,986 / 2,824. `logs/cora-clusters.log` |
| Table 2 Cora held-out | Production .675 and hybrid .718, B³ .767 and .828, 131 and 94 groups | Same. Production 3,364 / 986 / 2,248. Hybrid 3,875 / 1,306 / 1,737. `logs/cora-clusters.log` |
| Cora supplementary fuzzy grouping | Frozen title .65, evidence .65 with .10 author bonus and .06 conflict penalty | Same choices and dev/held-out count tuples, direct and grouped. Supplementary cluster checks also match. `logs/cora-fuzzy.log`, `logs/cora-lexical-clusters.log` |
| Table 3 Cora direct production | 10,677 / 3,559 / 6,507, F1 .680 | Same from the pair-isolation script. `logs/cora-direct.log` |
| Tables 3–4 and Fig. 2b lexical sweep | Character TF-IDF .833 at .50, .796 at .80. Jaccard .774 at .80. | .832933, .795827 and .773692. The complete comparison metrics, curves and error rows match the archive. `outputs/lexical/` |
| Fig. 3 Cora timing | At 1,295 records, 10.871 ms original batch and 5.240 ms exact-title batch | 5.012 ms and 2.745 ms on this host. The input order, every non-timing trial field and result count match the archive. `outputs/runtime/runtime_trials.csv`, `runtime_summary.csv`, `runtime_manifest.json` |
| Table 5 DBLP–Crossref | TP 1,025 / 1,410 / 1,377 / 1,377, grouped output 10,305 / 9,852 / 9,896 / 9,897 | Same groups and TP counts for production, hard veto, affirmative, and part veto. All four have 0 labelled FP. `logs/madi-clusters.log`, `logs/madi-full.log` |
| Table 5 DBLP–OpenAlex | TP 1,060 / 1,408 / 1,385 / 1,385, grouped output 10,273 / 9,843 / 9,875 / 9,876 | Same, with 0 labelled FP. Direct hard-veto counts are 1,410 for Crossref and 1,409 for OpenAlex before grouping. |
| §5.5 MaDI proposal audit | 142 rows, 61 Crossref plus 81 OpenAlex. Three confirmed false-link rows removed by the veto. | All 142 row identities reconcile with the fresh exports. The three removed link rows match the confirmed rows. The frozen pairwise audit also matches the archived JSON. `outputs/madi-pairs/`, `validation/results/madi_audit_pairwise_check.json` |
| Table 6 Crossref | 5/5 clear, 0/6 masked, one ambiguous selected positive, six three-record abstentions, one unrelated nonmerge | Same. Five other competing-deposit controls plus Nature give six three-record checks. Nature overlaps the positive set. Reciprocal fixture merges, four contradiction/chain/invalid fixtures reject. `logs/crossref.log` |

## Inputs and execution

- Main was at `2bb032e35efa72c766731d12e8ef20eac3f88b7c`. The original matcher is `57cdb319ffa411cbd8ad6b05f2a7d78e79655166`, and the revised matcher is `e26567fb9a9e478e98fa63e5b74e15b095802341`. See `git-commits.txt` and `source-checksums.txt`.
- Cora contains 1,295 records, 112 reference works and 17,184 positives. The seed-42 split has 783 development records from 56 works and 11,572 positives, and 512 evaluation records from 56 works and 5,612 positives. `cora-split.csv` assigns every original record ID and uses the minimum entity ID of each gold connected component as the manifest work identifier.
- ACL/arXiv contains 26 ACL Anthology records and 24 arXiv records, 26 works and 24 positive pairs. Crossref's frozen archive contains a 1,000-record scan, selected endpoint data and UTC capture metadata. `datasets.json` records SHA-256 values for the frozen files and the recovered investigator archive.
- MaDI revision `062058d09c8abd97026e6d4e9908b433753f58d3` supplied 6,666 unique pairs per test set, 1,666 positive and 5,000 negative. All pair endpoints resolve to the pinned JSONLs and none of the compared source IDs collide. The raw retrieval first failed at sandbox DNS. A subsequent approved network execution retrieved all five exact files.
- Python 3.11.9 ran in the dedicated venv. The archived NumPy 2.2.4, SciPy 1.16.1 and scikit-learn 1.7.1 versions were installed there. Initial package resolution failed under restricted networking. Cached packages and the approved PyPI route resolved the required dependencies, and the final package check passed. See `environment.json`, `requirements.lock`, and `logs/pip-check-final.log`.
- The supplementary MaDI export was redirected into the isolated results directory. Original source and predictions were kept separate. The exported Git history also passed a fresh historical Cora replay. The 26 offline matcher and parser tests passed. All fresh benchmark results were generated by execution.

## Discrepancies and next phase

See `DISCREPANCIES.md` for original and reproduced values, source locations, and manuscript implications. The Cora full/split FP differences were explained exactly by cross-split predicted pairs. The MaDI prose should say zero false positives on supplied negatives. The frozen ACL and Crossref evidence supports the specific tested denominators.

Retain this baseline as the reference for any approved study change. The next research phase should predeclare Cora threshold selection on development data, freeze the evaluation protocol before comparing thresholds, and define the ACL/arXiv, Crossref and MaDI audit sampling frames before adding examples. Those methodology changes are pending approval.


## Evidence status

- **VERIFIED BY FRESH EXECUTION** — ACL/arXiv production and lexical comparisons, both intake-cap protocols, ordering, Cora historical and revised matcher results, fuzzy and affirmative grouping, B³, direct pair probes, the lexical sweep, full pinned MaDI including its two group evaluations and 142-pair audit, and the frozen Crossref controls. The 270 timing trials also ran fresh.
- **SUPPORTED BY ARCHIVED OUTPUT** — the exact historical Windows timings and publisher adjudication provenance for the frozen MaDI labels. The MaDI proposal identities and veto outcomes were rechecked.
- **PARTIALLY REPRODUCED** — cross-platform timing comparability. Workloads and measurement protocol match. Absolute times differ with the OS, interpreter and host.
- **BLOCKED** — none of the requested baseline experiments.
- **NOT TESTED** — live provider retrieval, original human adjudication re-review, and the full application suite. The baseline needed neither network API access nor application credentials.
