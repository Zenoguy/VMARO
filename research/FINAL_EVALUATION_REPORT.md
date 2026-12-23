# MASTER REVISION REPORT
## VMARO — One Work, Many Records: Bibliographic Deduplication
**FXAIDS 2027 · Paper 121 · Task 13 · Experimental freeze, 20 December 2026**

### Status and scope

Tasks 1–12 are consolidated. This is a revision evidence package, not a rewritten manuscript or a new experiment. No matcher, retrieval API, threshold sweep, or additional data collection was invoked for this consolidation. The original and revised production snapshots remain fixed at `57cdb319ffa411cbd8ad6b05f2a7d78e79655166` and `e26567fb9a9e478e98fa63e5b74e15b095802341`, respectively. The main checkout at baseline and expanded Crossref freeze was `2bb032e35efa72c766731d12e8ef20eac3f88b7c`.

**Revision priorities.** The strongest contributions supported by the completed experiments are (i) controlled evidence of DOI-condition dependence and changes in capped distinct-work intake, (ii) the trade-off between conservative linkage and fuzzy recall with explicitly separated pair and group metrics, (iii) mechanism-specific relationship masking with a documented ancillary false merge, and (iv) exact accounting for incompletely labelled predictions. The expanded evidence improves coverage relative to the small original case studies. It does not establish general end-to-end research-agent quality.

All paths below are relative to the extracted consolidated package. The numerical index (`NUMERICAL_CLAIM_INDEX.csv`) locates numerical fields by artifact, row, condition and field name. The verification script validates source manifests, archived ZIP payloads, and key confusion-count arithmetic without performing matching. Primary source tables are supplied in full; rounded values displayed in this report refer to those files.

## 1. Completed task inventory and experimental provenance

| Task | Completed work | Evidence directory or archive |
|---|---|---|
| 1 | Read-only scientific audit of archived original manuscript, code and reproducibility gaps | `evidence/baseline-task2/archive/paper/`; `REPORT.md`, `DISCREPANCIES.md` in baseline directory |
| 2 | Frozen baseline reproduction including Cora, ACL, MaDI, Crossref controls, lexical and timing comparisons | `evidence/baseline-task2/` |
| 3 | Development-only Cora threshold grid v1 | `evidence/cora-threshold-v1/` |
| 4 | Development-only boundary amendment v1.1; frozen selection | `evidence/cora-threshold-v1-1/` |
| 5 | Frozen held-out Cora operating-point evaluation, uncertainty and error analysis | `evidence/cora-heldout-v1-1/` |
| 6 | Crossref Round 1 discovery and feasibility | `evidence/crossref-expansion-v1/` |
| 7 | Unresolved candidate author-review preparation | `evidence/crossref-author-review-v1/` |
| 8 | Supervisor Round 1 decisions, Round 2 discovery and adjudication preparation | `evidence/crossref-round2-preflight/`, `crossref-expansion-round2/`, `crossref-round2-independent-review/` |
| 9 | Approved expanded Crossref paired relationship-masking evaluation | `evidence/crossref-final-v1/`, original reproducibility ZIP |
| 10 | ACL expansion discovery, evidence and author workbook | `evidence/task10_evidence_bundle.zip` |
| 11 | Author-approved ACL expanded evaluation | `evidence/VMARO_Task11_reproducibility.zip`, indexed tables in `evidence/task11/` |
| 12 | MaDI audit reconciliation and partial-label identification bounds | `evidence/VMARO_Task12_reproducibility.zip`, indexed tables in `evidence/task12/` |

Task 1 identified limitations; Task 2 resolved the raw MaDI availability issue after approved retrieval at the exact Git revision and verified all five files. Do not retain earlier “MaDI unavailable” status as the conclusion. Baseline fresh reproductions cover the discrete manuscript results, 26 focused offline tests, and 270 timing trials. Historical timing values are archived and machine-specific. Full live application, live providers and downstream research outcomes were not tested. Source: `evidence/baseline-task2/REPORT.md`, `datasets.json`, `result-map.csv`, `DISCREPANCIES.md`, `environment.json`, and `logs/`.

## 2. Original and revised result map

### 2.1 ACL/arXiv: RQ1, DOI conditions and intake

The original 50-record NAACL 2025 cohort has 26 works and 24 version pairs. Task 10 screened 90 proceedings entries across ACL 2023, EMNLP 2024 and NAACL 2024 and retained 48 candidates: 26 version review candidates, 11 singleton review candidates and 11 held. Author-reviewed recommendations moved one ambiguous pair from the version queue to hold. Task 11 approved 25 version pairs and 11 singleton works; 12 held cases were excluded. The final expansion has 61 records, 36 works, 900 cross-source comparisons (25 positive and 875 different-work), while the combined pool has 111 records, 62 works, 3,038 cross-source comparisons (49 positive and 2,989 different-work). Original and expanded work IDs, record IDs and observed DOI roots are disjoint under the logged identity screen. Highest cross-cohort normalized-title similarity is .530; an overlap screen cannot certify every conceivable alias.

| Cohort | Positive pairs | Missing DOI TP/FP/FN | Missing DOI F1 | Distinct unlinked DOI TP/FP/FN |
|---|---:|---|---:|---|
| Original NAACL 2025 | 24 | 23/0/1 | .979 | 0/0/24 |
| Expanded only | 25 | 24/0/1 | .980 | 0/0/25 |
| Combined | 49 | 47/0/2 | .979 | 0/0/49 |
| ACL 2023 | 11 | 11/0/0 | 1.000 | 0/0/11 |
| EMNLP 2024 | 8 | 7/0/1 | .933 | 0/0/8 |
| NAACL 2024 | 6 | 6/0/0 | 1.000 | 0/0/6 |

The missing-DOI recalls are 23/24=.9583, 24/25=.9600 and 47/49=.9592. Precision is 1 on observed missing-DOI predictions and undefined with no distinct-DOI predictions. The original cohort was reproduced exactly. The two missing-DOI failures are NAACL 2025.10 (title prefix missing on arXiv) and EMNLP 2024.483 (Belém/Belem family-name difference; accents retained by frozen matcher). Explicit relationships are absent from the distinct-unlinked input condition. Both cases preserve author and source-title differences in natural metadata.

| Cohort | Cap | Missing DOI mean | Distinct DOI mean | Paired gain |
|---|---:|---:|---:|---:|
| Original | 5 | 4.991 | 4.808 | .183 |
| Original | 10 | 9.957 | 9.137 | .820 |
| Original | 20 | 19.753 | 16.299 | 3.454 |
| Expanded | 5 | 4.997 | 4.861 | .136 |
| Expanded | 10 | 9.983 | 9.388 | .595 |
| Expanded | 20 | 19.865 | 17.368 | 2.497 |
| Combined | 5 | 4.998 | 4.925 | .073 |
| Combined | 10 | 9.982 | 9.640 | .342 |
| Combined | 20 | 19.914 | 18.496 | 1.418 |

Each mean is from 1,000 paired uniform permutations with seed 20261116. A separate 1,000 permutations per scope and mode (seed 12345) yielded one pair-set pattern. Intake underfilled prefixes are tracked separately from redundancy; venue-only pools may have fewer than 20 works. The smaller cap gain in the combined pool reflects pool composition and is not comparable as a universal percentage improvement. Empirical paired intake percentiles are order sensitivity, not population confidence intervals. Direct-pair and pooled revised results agree on these frozen pools. Exact-title lexical and historical comparators remain separately represented, including original full baseline at cutoffs .80 (exact title 23/24; Jaccard 23/24; character TF-IDF 24/24). The original paper's cap result stays historical evidence rather than being replaced silently.

**Numerical sources:** `evidence/baseline-task2/validation/results/new_matcher_acl_results.json`, `outputs/lexical/comparison_metrics.csv` within baseline; `evidence/task11/scope_counts.csv`, `publication_pair_table.csv`, `publication_intake_table.csv`, `pair_metrics.csv`, `paired_intake.csv`, `paired_work_uncertainty.csv`, `order_stability.csv`, `baseline_reproduction_checks.csv`, `FINAL_REPORT.md`. Full trial and group evidence is inside Task 11 ZIP.

### 2.2 Cora: RQ2, historical versus frozen development and held-out comparisons

Cora contains 1,295 records, 112 reference works and 17,184 gold positive pairs. The seed-42 split uses 783 development records, 56 works and 11,572 positives, versus 512 held-out records, 56 works and 5,612 positives. Work and record overlap is zero. The original full-corpus exploratory analyses included held-out records; this is a frozen work-disjoint evaluation with historical exploratory exposure, not a pristine unseen benchmark.

Original baseline results (reproduced unchanged):

| Scope | Revised production TP/FP/FN | Affirmative grouped TP/FP/FN | Pair F1 production/hybrid | B³ F1 production/hybrid |
|---|---|---|---|---|
| Full | 10563/3494/6621 | 12623/4191/4561 | .676/.743 | .751/.815 |
| Development | 7199/1722/4373 | 8748/1986/2824 | .703/.784 | .768/.839 |
| Held-out | 3364/986/2248 | 3875/1306/1737 | .675/.718 | .767/.828 |

Full-pool FP exceeds within-partition sums by 786 for revised production and 899 for hybrid. These are cross-split predicted pairs. The historical title-based production replay across full Cora had 12,907 TP, 3,868 FP, 4,277 FN (F1 .760152). Revised production direct full-pair probing had 10,677 TP, 3,559 FP and 6,507 FN (F1 .680 rounded). These are different revisions and evaluation protocols.

Threshold selections and fixed held-out lexical results:

| Method | Original .80 full exploratory direct F1 | Development v1 threshold/F1 | Development v1.1 threshold/F1 | Held-out .80 direct F1 | Held-out v1 direct F1 | Held-out v1.1 direct F1 |
|---|---:|---|---|---:|---:|---:|
| Character TF-IDF | .795827 | .50/.889360 | .475/.889369 | .787672 | .789349 | .785870 |
| Token Jaccard | .773692 | .50/.884529 | .45/.886643 | .749335 | .804553 | .804586 |
| Affirmative hybrid | — | .65/.812130 | .65/.812130 | — | .719250 | .719250 |

The original full-corpus .50 exploratory F1 values were .832933 TF-IDF and .817185 Jaccard. V1 selected the lower-bound .50 lexical cutoff by direct pair F1, then higher precision, then higher cutoff. V1.1 expanded the development grid and selected interior cutoffs .475 and .450; the hybrid remains .650. The v1.1 TF-IDF development increment over v1 is .000008850, Jaccard increment .002113812. The hybrid plateau is structurally influenced by raw cosine floor .55 plus .10 author bonus; the 11,201 author-supported eligible edges have minimum .661205, and 211 publication-only eligible edges have observed minimum .821563. The .50/.55/.60/.65 hybrid accepted edge sets, partitions and induced pairs are identical. These are fixed results, not a reason to tune after held-out outcomes.

| Held-out condition | Direct TP/FP/FN | Direct F1 | Group-induced F1 | B³ F1 |
|---|---|---:|---:|---:|
| TF-IDF .800 | 4613/1488/999 | .787672 | .780844 | .870847 |
| TF-IDF .500 | 4847/1822/765 | .789349 | .795177 | .889100 |
| TF-IDF .475 | 4861/1898/751 | .785870 | .795177 | .889100 |
| Jaccard .800 | 4082/1201/1530 | .749335 | .745614 | .813798 |
| Jaccard .500 | 4806/1529/806 | .804553 | .804478 | .890028 |
| Jaccard .450 | 4807/1530/805 | .804586 | .806118 | .891640 |
| Affirmative hybrid .650 | 3912/1354/1700 | .719250 | .718058 | .828377 |
| Historical production 57cdb31 | 3895/1043/1717 | .738389 | .738389 | .806756 |

The hybrid improves grouped F1 and B³ against the revised production baseline (.675366/.766596) but has lower grouped F1 than historical production (.738389) and higher B³ (.806756). Report both baselines. Jaccard .450 improves held-out direct F1 over .800 by .055252, 95% paired reference-work percentile interval [.026826,.108572]. Its increment over .500 is .000033, interval [-.000200,.000311]. TF-IDF .475 minus .500 is -.003479, interval [-.028471,.003764]; all TF-IDF direct cutoff contrast intervals span zero. The broader Jaccard cutoff improvement is supported on the frozen partition, whereas the incremental amendment is negligible. Full and held-out values reflect different fitting and scoring populations.

Historical timing at 1,295 rows was 10.871 ms for original batch matcher and 5.240 ms for exact-title batch. Fresh Linux replay medians were 5.012 ms and 2.745 ms. Historical Windows/Python 3.13.3 and fresh Linux/Python 3.11.9 are different environments; non-timing fields reproduced but absolute timing comparability is limited. These are offline microbenchmarks excluding API and inference latency.

**Numerical sources:** `evidence/baseline-task2/result-map.csv`, `logs/cora-clusters.log`, `logs/cora-direct.log`, `outputs/cora-fp-decomposition.json`, `outputs/lexical/comparison_metrics.csv`, `outputs/runtime/runtime_summary.csv`; `evidence/cora-threshold-v1/outputs/development_threshold_metrics.csv`, `evidence/cora-threshold-v1-1/outputs/expanded_threshold_metrics.csv`, `hybrid_plateau.json`, `paired_work_bootstrap.json`; `evidence/cora-heldout-v1-1/heldout_results.csv`, `UNCERTAINTY.md`, `uncertainty.json`, `ERROR_ANALYSIS.md`.

### 2.3 Crossref: RQ3, deposited relationships and trustworthy abstention

The archived baseline six positives had five unambiguous merged cases and one ambiguous competing-claimant abstention; all six masked positives stayed separate. Six three-record competing-deposit controls include the same underlying Nature case plus five other cases; one unrelated pair remained separate. Candidate relation extraction can report edges whose endpoints were unfetched, so final group outcomes must be the scoring target. Constructed reciprocal, conflicting, chain and malformed-DOI fixtures are separate branch tests.

Discovery: Round 1 retained 53 leads, 45 screened in, 16 first-pass same work, four different works, 25 unresolved and eight excluded. The 25 unresolved rows were prepared for supervisor review; the authoritative decisions were 13 same-work, 10 ancillary negatives and two unresolved. Round 2 added 28 comparisons with 15 potential positives, nine unresolved, four potential hard negatives, 46 records and four negative blocks. The author accepted the subsequent AI single-reviewer workbook (23 same-work, four ordinary negative, one unresolved) and approved scoring. The frozen eligibility ledger begins with 81 comparisons, removes eight prior exclusions, three unresolved, five duplicate object-alias comparisons and one unavailable ancillary endpoint. It retains 64 eligible comparisons, 104 DOI records, 53 cases and 42 dependency blocks.

The primary panel contains 46 version positives from 39 distinct positive works and eight ordinary hard negatives from six independent negative-control blocks. The broad panel has four additional archival/retrospective positives and six ancillary negatives. Fifty eligible same-work pairs is achieved only by counting the archival/retrospective stratum; the core target of 50–100 version pairs remains four short at its lower end.

| Scope | Original relationship metadata A TP/FP/FN/TN | Masked B TP/FP/FN/TN | A P/R/F1 |
|---|---|---|---|
| Primary 46 positives + 8 negatives | 23/0/23/8 | 0/0/46/8 | 1/.500/.667 |
| Authority cutout 30 + 4 | 15/0/15/4 | 0/0/30/4 | 1/.500/.667 |
| All 64 eligible | 25/1/25/13 | 0/0/50/14 | .962/.500/.658 |
| Archival positives | 2/0/2/0 | 0/0/4/0 | 1/.500/.667 |
| Ancillary negatives | 0/1/0/5 | 0/0/0/6 | 0/undefined/0 |

Masking removes all Crossref relationship fields and leaves the other features, cases and order identical. All B precisions are undefined. A primary misses consist of 12 multi-claimant positives and 11 no-direct-Crossref-edge mixed-registry pairs. Ten active conflict abstentions occur in A (zero in B). The ancillary A27 error is an incorrectly typed/asserted isolated Figshare posted-content relation to the article. Ordinary false merge rate A is 0/8; ancillary rate is 1/6. The author-accepted first-pass authority cutout preserves case context while excluding 20 first-pass scored rows (16 positives, four negatives) from the denominator.

| Scope | Blocks | Paired Δ recall, A−B (95% percentile interval) | Paired Δ F1 (95% percentile interval) |
|---|---:|---|---|
| Primary | 34 | .500 [.333,.700] | .667 [.500,.824] |
| Authority cutout | 22 | .500 [.303,.760] | .667 [.465,.864] |
| All eligible | 42 | .500 [.339,.683] | .658 [.500,.800] |

These are 4,000 paired dependency-block bootstrap replicates, seed 20261218, conditional on this selected panel and fixed predictions. They do not estimate prevalence or out-of-panel risk. No masked precision difference interval exists; degenerate observed primary precision and false-merge bootstraps cannot establish universal safety.

**Numerical sources:** `evidence/baseline-task2/logs/crossref.log`; `evidence/crossref-expansion-v1/summary.json`; `evidence/crossref-round2-preflight/verified_v1_adjudications.csv`; `evidence/crossref-expansion-round2/summary.json`; `evidence/crossref-final-v1/freeze_summary.json`, `eligibility_ledger.csv`, `metrics.csv`, `paired_block_uncertainty.json`, `case_diagnostics.csv`, `relation_diagnostics.csv`, `pair_predictions.csv`, `FINAL_REPORT.md`.

### 2.4 MaDI-Bench: labelled performance and incomplete labels

Both exact pinned MaDI test sets supply 1,666 positives and 5,000 negatives. The reported aggregate sums are replay instances, not independent work counts. Task 12 reconciled the 142 audit rows against the existing reproduced affirmative increment outside the supplied labels.

| Pooled method | TP | FP | FN | Labelled recall | F1 | Unlabelled predicted |
|---|---:|---:|---:|---:|---:|---:|
| Current grouped | 2085 | 0 | 1247 | .62575 | .76980 | 229 |
| Hard-veto direct | 2819 | 0 | 513 | .84604 | .91660 | 403 |
| Hard-veto grouped | 2818 | 0 | 514 | .84574 | .91642 | 392 |
| Affirmative grouped | 2762 | 0 | 570 | .82893 | .90647 | 371 |
| Numbered-part ablation | 2762 | 0 | 570 | .82893 | .90647 | 368 |

Crossref grouped TP sequence is 1025/1410/1377/1377. OpenAlex grouped TP is 1060/1408/1385/1385. Labelled precision is 1.000 for all methods (zero FP among supplied negatives). The affirmative hybrid adds 677 labelled positives and 142 unlabelled instances relative to current. Hard-veto grouped adds 733 labelled positives and 163 unlabelled instances relative to current. Relative to hard-veto grouped, affirmative grouping removes 65 labelled positives and adds nine, removes 27 unlabelled predictions and adds six. The difference is not a simple subset. No actual precision improvement follows merely from fewer unlabelled predictions.

| Replay | Metadata support | Suspected nonduplicate | Unresolved | Confirmed false |
|---|---:|---:|---:|---:|
| Crossref | 19 | 14 | 27 | 1 |
| OpenAlex | 21 | 35 | 23 | 2 |
| Total 142 instances | 40 | 49 | 50 | 3 |
| 139 unique endpoint pairs | 40 | 47 | 50 | 2 |

The 142 adjudication rows are mutually exclusive by replay. Three endpoint pairs repeat across pools; C47/O46 is a confirmed false pair, and O47 connects the same Part 2 to another Part 1 representation. Thus three confirmed false instances concern one numbered-part publication contrast, two distinct endpoint pairs. The exact part veto removes these three and changes no supplied-label predictions. Six archived external support cases include three metadata-supported and three unresolved cases; the original triage is left unchanged. The other labels cannot be assumed true or false.

The logical precision interval over all emitted pairs is [T/N,(T+U−K)/N], where T is known labelled true, U unlabelled, K known false outside labels, N total predictions. The following are identification bounds, not estimated or confidence intervals:

| Method | Strict lower | Strict upper |
|---|---:|---:|
| Current grouped | 90.10% | 100% |
| Hard-veto direct | 87.49% | 99.91% |
| Hard-veto grouped | 87.79% | 99.91% |
| Affirmative grouped | 88.16% | 99.90% |
| Numbered-part ablation | 88.24% | 100% |

The audit alone has strict precision range 0–139/142 (97.89%); conditioning on six externally supported cases being true raises lower bound to 4.23%, and conditioning on all 43 metadata/external-supported instances being true raises it to 30.28%. After the veto the remaining 139 instances have strict range 0–100%; conditional lower bounds 4.32% and 30.94% respectively. The 139 unique-endpoint audit is a separate scope with 137/139 strict upper bound. Full-corpus recall cannot be identified because true unlabelled nonpredictions are unknown. On the restricted universe of supplied gold plus x assumed true audit instances, current recall is 2085/(3332+x) and affirmative/part recall is (2762+x)/(3332+x), x ∈ [0,139]. The endpoints are 60.07–62.58% and 82.89–83.58% respectively; these are conditional sensitivity calculations, not corpus recall.

**Numerical sources:** `evidence/task12/labelled_metrics.csv`, `audit_distribution.csv`, `audit_reconciled.csv`, `method_transitions.csv`, `numbered_part_cases.csv`, `prediction_precision_bounds.csv`, `audit_precision_bounds.csv`, `restricted_recall_sensitivity.csv`, `FINAL_REPORT.md`; baseline `logs/madi-full.log`, `logs/madi-clusters.log`, `validation/results/madi_audit_pairwise_check.json`.

## 3. Reviewer concern and evidence response matrix

The verbatim external reviewer reports and submission-system identifiers were not present in the available frozen research artifacts or the accessible paper archives. Task 10 explicitly attributes the limited 24-pair, single-proceedings ACL sample concern to Reviewer 1. The remaining rows map the research concerns expressed by the task briefs and documented gaps in the original paper. They cannot be assigned to specific reviewers or represented as a verbatim exhaustive response letter without the actual reports. Before submission, the author must reconcile this concern-level mapping with each original comment.

| Concern / provenance | Evidence produced | What to say | Status or residual requirement |
|---|---|---|---|
| Reviewer 1, limited ACL/arXiv sample | Tasks 10–11, 25 additional approved pairs across three proceedings; original plus expansion 49 | Confirm effect within original and expanded pools; report venue-specific and combined outcomes | Addressed experimentally; selected evidence-conditioned sample, approval provenance disclosed |
| Threshold selection / lower-grid boundary (Tasks 3–5) | Development-only predeclared grid and amendment, frozen work-disjoint held-out comparisons | Explain selection criteria, retain all operating points and historical exposure | Addressed within existing split; no claim of independent external generalization |
| Lack of robustness / uncertainty (Tasks 4–5, 9, 11) | Work/bootstrap contrasts, dependency-block relation ablation, paired permutations and Wilson intervals | Quantify conditional uncertainty, distinguish from missing-label bounds | Conditional only; no external replication |
| Lexical versus evidence-gated matching and error trade-offs (Tasks 2–5) | Historical vs revised matcher, direct vs grouped comparisons, B³ and error examples | Report lower historical-baseline hybrid F1, Jaccard gain and ambiguous cases | Addressed; no universal superiority |
| Limited relationship examples and diversity (Tasks 6–9) | 81 discovery comparisons, 64 eligible, primary 46 positives + eight ordinary negatives | Report A/B pairing, separate archival and supplements, 34 primary dependency blocks | Core target lower boundary missed by four; selected panel remains small |
| Multi-claimants and relationship correctness (Tasks 6–9) | 10 active conflict abstentions, 12 core multi-claimant misses, A27 false merge | Explain guard and risk of incorrect claims | Addressed mechanism-specific; representative false-merge rate unknown |
| Independent ground truth and review (Tasks 7–11) | Workbook queue, supervisor decisions, accepted AI review, authority cutout, ACL approval | Explicitly distinguish human review, collective approval and AI recommendations | Individual confirmation / second independent reviewer outstanding as described below |
| Incomplete benchmark labels, false precision claims (Task 12) | Exact 142 audited instances, 3 false instances and strict/conditional bounds | Distinguish label-scoped precision versus emitted-set identification bounds | Addressed logically; full corpus truth unavailable |
| Reproducibility / artifact availability (Tasks 1–2, 5, 9, 11–12) | Pinned inputs, exact hashes, archived and fresh outputs, local and published artifact scope | Provide artifact locator and environment; no claims of public raw availability | Verify final external release scope before submission |
| Trustworthy AI contribution and deployment claims (all tasks) | Measurable intake, abstention and error analysis, source and label provenance | Focus on inspectable bibliographic identity and evidence coverage | No end-to-end agent efficacy, live latency, or deployment proof |

## 4. Uncertainty and threats to validity

| Analysis | Unit and method | Interpretation |
|---|---|---|
| Cora development v1.1 and held-out | 4,000 paired reference-work weighted bootstrap replicates, seed 20261218; within-work multiplicity and cross-work product; fixed model/partitions | Conditional sampling variability of fixed outputs; no refit, selection correction, label-error uncertainty or multiplicity adjustment |
| Crossref expanded | 4,000 paired dependency-block bootstrap draws, seed 20261218 | Conditional uncertainty of the selected panel; observed precision degeneracy and undefined B precision |
| ACL expanded recall | Wilson 95% per positive work, 10,000 paired stratified positive-work bootstrap draws, seed 20261220; exact paired discordance test | Descriptive for selected works; original/expanded paired gain intervals [.875,1] and [.88,1], combined [.897959,1]; dependent scopes and small venues |
| ACL intake | 1,000 fixed-pool paired permutations; empirical difference percentiles | Conditional order variability, not confidence intervals about new scholarly populations |
| MaDI | Logical identification bounds on emitted pairs and restricted-recall sensitivity over x | No statistical interval, no prevalence assumption, no full-corpus recall |

**Internal validity:** DOI ablations manipulate only specified metadata fields; they demonstrate mechanism behavior under controlled inputs. They do not estimate discovery success. Cora direct and group-induced protocols are distinct. Raw benchmark disagreement can reflect label imperfections. Shared versions, repeated source representations and groups make pair observations dependent.

**Selection and construct validity:** ACL selection is conditioned on OpenAlex indexing, available source metadata, compatible titles and author lists. Singleton status is relative to the pool, not proof no preprint exists. Crossref panels enrich explicit edges, missing-edge cases, difficult contrasts and version sequences, and contain six independent ordinary negative blocks. Crossref chronology, DOI aliases and supplemental object roles matter; no universal work equivalence follows from a registered identifier. MaDI labels do not identify all pairs; audit selection is conditional on affirmative proposals. Cora is historical, DOI-sparse, and previously explored.

**External validity:** No full live provider search, reliability, ranking calibration, latency, downstream agent-quality, reader outcomes, or representative benchmark spanning scholarly domains was established. Do not extrapolate microbenchmark runtimes to application performance. Repository author parsing, title normalization and exact DOI compatibilities may fail on non-Latin names, accents, altered titles, sparse metadata and version chains. Source metadata may drift; frozen snapshots represent the recorded capture.

## 5. Human and AI-assisted adjudication provenance

| Evidence | Actual provenance | Outstanding requirement before strong human-ground-truth claim |
|---|---|---|
| Original ACL/arXiv labels | Archived investigator verified-counterpart notes and original fixed record CSV | Independent audit not performed during Task 2; confirm desired author documentation |
| Cora / MaDI labels | Supplied benchmark labels, pinned bytes and reproduced experiments | Gold label quality not independently relabelled; avoid treating all disagreements as true bibliographic errors |
| MaDI 142 rows | Original metadata triage plus historical publisher-confirmed false rows; six supplementary archived externally supported examples | No new human annotation in Task 12. Suspected and unresolved remain uncertain; no complete manual ground truth |
| Crossref Round 1 unresolved queue | Supervisor completed workbook and verified CSV (13 same-work, 10 ancillary negatives, two unresolved) | Preserve supervisor authority and exclusions; individual provenance for 20 first-pass comparisons remains absent |
| Crossref Round 2 | AI single-reviewer workbook accepted by author, 28 decisions | Original protocol requested two independent reviewers; second reviewer or agreement statistic unavailable. Authority cutout excludes Round 1 first-pass comparisons but retains author-accepted Round 2 |
| ACL Task 10–11 | AI recommendations matched all 48 original inventory rows; author directly reviewed NAACL .317/.393/.132 and held EMNLP .165, then explicitly approved full 25/11/12 collection | Remaining 44 decisions are collectively approved AI-assisted recommendations, not separately independently human-verified; disclose exact scope and avoid implied inter-rater agreement |

The user gave the explicit approval used for Task 11 after reconciliation. The approved labels are frozen and held candidates remain excluded. Author identity beyond participant in chat was not independently established. These limitations must appear in the Methods and Disclosure, with cross-reference to the full eligibility/adjudication ledgers. Outstanding verification is a manuscript claim/provenance requirement and is not authorization to reopen experiments.

## 6. Trustworthy AI contributions supported by the actual experiments

- **Evidence availability:** controlled capped intake demonstrates how unresolved record versions can displace unique works. The expanded cohort supports a 2.497-work mean gain at cap 20 for missing DOI relative to distinct unlinked DOI; combined gain 1.418. This measures a bibliographic input property of a research agent.
- **Identity provenance and abstention:** explicit deposited relations enable positive cross-DOI resolution, and conflict guards suppress multi-claimant merges; the A27 ancillary error and 23 primary misses expose the corresponding risks.
- **Inspectability:** pair-level reasons, frozen source evidence, record-vs-work identity, and explicit unknown labels distinguish recoverable failures from uncertain truth. The numbered-part ablation isolates an actual failure mode.
- **Evaluation transparency:** reference-work splits, original/revised comparator separation, fixed threshold choices, direct/grouped/B³ metrics, dependency-aware uncertainty and logical partial-label bounds support auditable claims. The contribution is rigorous measurement of bibliographic identity and evidence intake, rather than a newly proven safety guarantee or AI capability.

## 7. Original manuscript inconsistencies and outdated claims

The archived manuscript snapshot is `evidence/baseline-task2/archive/paper/main.tex` and `sections/*.tex`. This is the manuscript archived with the reproduced baseline; the exact external submitted version should be checked by the author before editing.

| Location | Outdated or easily misinterpreted claim | Required revision |
|---|---|---|
| Abstract, Intro, Methods, Results 5.1; Table 1 | ACL corpus 50 records, 24 pairs from first 26 NAACL papers | Preserve original as baseline, add expanded 61/36/25 and combined 111/62/49 plus venue rows |
| Results Fig. cap-lexical | Original cap-20 means 19.753/16.299 | Keep as original, add expanded and combined means/paired permutation evidence; no extrapolation to actual agent output |
| Results Cora Threshold Sensitivity | Independent threshold selection remains an open question | Replace with development grid/amendment and frozen held-out test, disclose historical full-corpus exposure |
| Table 2 / Table 3 | Revised production grouped and direct scores and historical original production can be mistaken for one baseline | Specify revision and scoring method; retain 786/899 cross-split FP explanation |
| Lexical comparison | Highest displayed F1 at .80 full-corpus may be read as method dominance | State protocol, cutoff and corpus; contrast held-out Jaccard and TF-IDF amendment results |
| Runtime figure | Archived Windows medians | Retain historical values with environment and fresh Linux comparison; offline only |
| MaDI wording in baseline discrepancy | Earlier wording “no positives and precision 1.000” was erroneous; archived Results section already says zero FP on supplied labels | Ensure all summary/abstract tables distinguish zero labelled FP, unlabelled predictions, known false and bounds |
| MaDI audit §5.5 / extension | Three false proposals can be read as three independent failures; 142 can be read as all unlabelled predictions | Clarify 142 incremental replay instances, 139 unique pair keys; 371 total affirmative unlabelled; three false rows, two keys, one publication contrast |
| Table 6 / Crossref Methods | Six positives and six competing-deposit cases may double count Nature; candidate edge can be confused with actual merge | Keep baseline with shared Nature case and final grouping outcomes. Add expanded A/B table and ancillary error |
| Discussion | “small and single-venue” ACL and five selected Crossref positives accurately describe original but are outdated as full-study scope | Reframe original as baseline; discuss expanded results, conditional limitations and provenance |
| Artifact Availability and Disclosure | Archived AI assistance described organization and language editing only | Add AI-assisted evidence screening/recommendations and author acceptance, second-review gaps, local vs published artifacts |
| Conclusion | Original 23/24 and Cora .675→.718 only | Include expanded 24/25 missing and 0/25 distinct, retained baseline, scoped Crossref/MaDI findings and limitations |

Source cross-check: baseline `DISCREPANCIES.md` identifies raw JSON guard-stored precision 0.0 despite undefined denominator, order-stability field names that actually store pair cardinality, distinct Cora author-parser diagnostics (9 vs 133), CRLF/LF equivalent manifest, and historical/fresh timing differences. Do not silently rewrite source result files.

## 8. Proposed section-by-section manuscript revision plan

1. **Title/abstract:** retain bibliographic deduplication focus. Summarize expanded evidence by cohort and mechanism. Avoid “perfect precision” and broad agent-quality claims.
2. **Introduction / RQs:** preserve RQ1 capped coverage, RQ2 production and offline comparator trade-offs, RQ3 explicit relationship effects. Explain work vs registered record identity and risk of both redundant slots and false merges.
3. **Related work:** retain original bibliographic identity and research-agent context; position the controlled evaluation rather than claiming unsupported algorithmic novelty. Verify any literature claims at future manuscript-editing stage.
4. **System and Method:** pin original/revised implementation; distinguish production matcher from offline fuzzy and part-veto experiments. Add deterministic sampling, approval and work/block identities, DOI projections, relation-only masking, fixed thresholds, pair/group/B³ metrics, uncertainty method, labels vs audit.
5. **Results RQ1:** original, expanded, combined and venues as separate rows. Include capped intake 5/10/20 and error examples; pair-set stability and permutation sensitivity.
6. **Results RQ2:** preserve baseline Cora tables and original sweep as historical. Add development threshold selection, held-out matrix and paired contrasts; explicitly compare historical and revised production. Present MaDI supplied-label metrics and outside-label counts; numbered-part cases and identified precision bounds.
7. **Results RQ3:** historical six-pair demonstration separate from final expanded panel. Add A/B primary and diagnostic scopes, authority cutout, case/relationship failure accounting and block intervals.
8. **Discussion/Limitations:** report selection conditioning, incomplete labels, overlap/dependency, historical exposure, author-review limits, scope of inference and observed error modes. Explain precision–recall trade-off without safety guarantees.
9. **Conclusion:** quantify supported mechanism-specific findings; negative and non-improvement findings included. No new system claims.
10. **Artifact availability and AI disclosure:** provide commit, dataset revision/hash, environment, archived-vs-fresh outputs, exact reproducibility packages, AI evidence/review roles, outstanding verification.
11. **Supplement:** full tables, per-venue results, eligibility/adjudication ledgers, complete paired uncertainty, frozen thresholds, raw historical/reproduced controls, limitations and checksums.

No manuscript source was edited. This sequence is a plan for the subsequent revision phase.

## 9. Final publication-ready assets

`publication/MASTER_TABLES.tex` contains generated combined manuscript tables for Cora, ACL, Crossref and MaDI using the frozen CSVs. It does not overwrite existing table files. Use booktabs. The source-specific final tables for Crossref, ACL and MaDI remain in their dedicated subdirectories. The following figure selection is recommended:

| Figure purpose | Asset (within publication/) | Qualification |
|---|---|---|
| Cora development threshold sensitivity | `cora_development_v1_1/f1_threshold.png`, `precision_recall.png` | Development grid only |
| Cora frozen held-out | `cora_heldout/heldout_f1_intervals.png`, `lexical_protocol_comparison.png` | Work-weighted conditional intervals; historical comparator protocol labelled |
| ACL expanded recall and intake | `acl/figure1_recall.pdf`, `figure2_intake.pdf`, `figure3_paired_intake.pdf` | Wilson descriptive recall intervals and empirical permutations, respectively |
| Crossref relationship effects | `crossref/figure1_paired_performance.pdf`, `figure2_scope_outcomes.pdf`, `figure3_paired_uncertainty.pdf` | Primary vs diagnostic scopes; dependency-block uncertainty |
| MaDI audit and bounds | `madi/publication_tables.tex`, `madi/figure_identification_bounds.pdf` plus audit and bound CSVs | Logical identification ranges, not confidence intervals |
| Historical comparators and pipeline | `historical_baseline/` | Historical manuscript figures, keep labelled as historical; do not imply new results |

The source-specific ZIPs retain original plotting scripts and numerical inputs. Existing published-quality vectors are preserved where available; Cora amended and held-out figures were originally raster outputs. Do not merge scales or confidence intervals from unrelated experimental scopes.

## 10. Reproducibility and availability statement

The master package contains the archived manuscript used for comparison; baseline frozen inputs (including exact five MaDI files), isolated source snapshots and archived Git bundle; baseline result maps/logs; development and held-out Cora runs; Crossref discovery captures and review records; final Crossref ZIP; Task 10 evidence ZIP; Task 11 and 12 reproducibility ZIPs; publication tables and figures; and a master checksum manifest. The historical venv, wheel cache, unpacked duplicate Git history and generated node_modules are omitted. Original environment records, requirements, commands and source hashes remain available. Some historical runners reference their original absolute local paths; reconstruct the recorded environment/paths before rerunning in another environment. No reruns required for this consolidation.

The research-only branch `codex/research-artifacts`, commit d9d9f57, published a curated subset through Round 2 discovery. Its README states Round 2 replay pending because that release predates the final Tasks 9–12. Those newer results exist in this local package. Do not claim all raw evidence or adjudication workbooks are publicly released. Author must confirm permission and release scope for raw benchmark/captured metadata and review records before external redistribution. No remote publication was performed during Task 13.

For local verification, extract the master ZIP, run `sha256sum -c SHA256SUMS`, then `python verify_and_index.py` for source manifests and arithmetic. The master index includes the original result map with exact result locations as well as key final CSV rows. The individual task packages retain their own README and replay instructions. Verification reads existing outputs only.

## 11. Claims that must not be made

- Perfect precision, no false merges, or guaranteed safe linking. MaDI's three false instances and Crossref A27 directly demonstrate failures.
- Full-corpus MaDI recall, true false-positive prevalence, or unbiased precision inferred from proposal triage. Identification bounds are not statistical confidence intervals.
- Forty metadata-supported cases or 49 suspected cases as independently verified ground truth; 50 unresolved as negatives or positives.
- Three independent numbered-part scholarly failure modes or 142 unique works. Counts are replay instances with repeated endpoints.
- Fifty primary Crossref version pairs. The strict primary panel contains 46; 50 includes four archival/retrospective positives.
- Independent double-human adjudication, inter-annotator agreement, or individual author verification of every ACL or Round 2 Crossref case.
- Fifty combined ACL positives (actual 49), a representative random ACL/preprint sample, or proof of global absence of singleton preprints.
- A pristine unseen Cora split, globally optimal thresholds, superiority of both amended cutoffs, or equal historical/revised production baselines.
- General precision improvement from stricter gating on unlabelled links; reduced unlabelled counts alone do not identify truth.
- General causal effect on research-agent answer quality, retrieval recall, publication coverage, API reliability, end-to-end latency or actual deployment benefits.
- Public availability of every private review record or raw snapshot; a curated repository release and local package are different availability scopes.
- Reviewer satisfaction, acceptance or exhaustive point-by-point response without the actual reviewer reports.

## Freeze declaration

The experimental phase is closed. This consolidation uses only previously completed artifacts and existing metadata. Production code, thresholds, datasets, original manuscript and Tasks 1–12 outputs remain preserved. The next activity is manuscript revision using these frozen results, after the author resolves the reviewer-report mapping and decides how narrowly to describe the adjudication evidence.
