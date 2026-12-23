# Crossref expanded paired evaluation

**20 December 2026 · VMARO · Task 9**

## Abstract

We evaluated the frozen VMARO DOI-aware grouping mechanism on a curated Crossref discovery panel comprising 46 eligible manuscript-to-publication pairs and eight ordinary hard negatives. These 54 comparisons represent 39 positive scholarly works, six independent negative-control blocks and 34 dependency blocks. Four archival or retrospective same-work pairs and six ancillary negatives were evaluated as additional scope-specific diagnostics. With original relationship metadata, the primary panel yielded 23 true positives, zero false positives and 23 false negatives (precision 1.000, recall 0.500, F1 0.667). Masking all Crossref relationship metadata produced no merges, yielding recall and F1 of zero, with precision undefined. The paired dependency-block bootstrap estimated a recall difference of 0.500 (95% percentile interval 0.333–0.700) and an F1 difference of 0.667 (0.500–0.824). One supplementary-material false merge occurred outside the primary panel. The study examines the dependence of a specific offline grouping mechanism on deposited relationships in a selected diagnostic panel.

## 1. Dataset construction and eligibility

Round 1's verified supervisor CSV and workbook were cross-checked against their preserved SHA-256 manifest. Round 2's completed Reviewer 1 workbook supplies its 28 decisions directly. The user explicitly accepted this workbook as the adjudication record and authorized Task 9. The 20 original independently evidenced Round 1 comparisons are included at the user's instruction under their original first-pass provenance, since the supervisor workbook covered only the previously unresolved queue. Individual author votes for those 20 rows are absent, and an approval-sensitive cutout is reported below. The six historical baseline positives and their historical controls remain reserved under the original protocol.

| Candidate source | Same work before eligibility | Ordinary negative | Ancillary negative | Unresolved | Previously screened out |
|---|---:|---:|---:|---:|---:|
| Round 1 supervisor | 13 | 0 | 10 | 2 | 0 |
| Round 1 independent evidence | 16 | 4 | 0 | 0 | 8 |
| Round 2 single reviewer | 23 | 4 | 0 | 1 | 0 |
| **Total** | **52** | **8** | **10** | **3** | **8** |

The ledger contains all 81 discovery comparisons and the original decisions. Eligibility removes eight historically screened-out rows, three unresolved comparisons, five duplicate comparisons involving same-object DOI aliases and one ancillary comparison with an unavailable endpoint. It retains 64 eligible labelled comparisons, 104 distinct DOI records, 53 cases and 42 dependency blocks.

| Evaluation scope | Raw labelled rows | Eligible rows | Scope detail |
|---|---:|---:|---|
| Manuscript/publication version positives | 46 | 46 | 39 distinct underlying works |
| Ordinary hard negatives | 8 | 8 | Six independent contrast blocks |
| Archival/retrospective same-work | 6 | 4 | Four distinct underlying works |
| Ancillary negatives | 10 | 6 | Four independent ancillary-object families |
| Unresolved | 3 | 0 | A31, C-A31-1, R2-A08 |
| Prior screening exclusions | 8 | 0 | Preserved separately |

Eligibility details and independent source links appear in [eligibility.md](eligibility.md). R2-A05's Zenodo DOI is explicitly cited by the author's university publication list for the journal article. The issue is dated 2024, while the preprint and Zenodo deposit occurred in February 2025. The archive includes a manuscript document and the actual online publication chronology is uncertain. Its same-work decision is retained in the archival/retrospective category. R2-A11 similarly represents a SocArXiv deposit in 2024 of a journal work published in 2023. Round 1 A30 and A32 are confirmed archival copies, with unversioned/versioned DOI aliases collapsed. The three unversioned ancillary aliases are also excluded as duplicate comparisons. A29 retains its confirmed ancillary-negative decision, but its HTTP 404 publication endpoint precludes a full frozen record and thus scoring.

The core target is 46 eligible version pairs. The broad same-work collection reaches 50 eligible pairs only when the four archival/retrospective comparisons are included. There are 43 distinct positive underlying works in that collection. The intended 50–100 ordinary version-pair target therefore remains four pairs short at its minimum.

### Identity, dependency and provenance verification

The freeze script validated 81 unique unordered discovery DOI pairs, zero exact DOI overlap between rounds, zero overlap with the 18 historical reserved Crossref DOIs, and all 28 prior-reserve title/version-stem screening results. The original Round 2 conservative title screen is a discovery overlap check and cannot prove absence of all aliases. Within the eligible universe, every positive maps to one adjudicated identity component and every negative crosses components. Repository revisions and related contrast cases retain shared dependency blocks. Same-object aliases are recorded in the eligibility ledger. Ancillary revisions share family-level case blocks and are never assigned to the associated article's scholarly identity. Standalone record components represent the available positive evidence, including supplementary objects whose cross-revision equivalence was outside the scored universe.

The master record projection is keyed by normalized DOI, and each distinct DOI has one metadata snapshot and checksum. Every case uses a deterministic DOI order and thus has no duplicate record. Repeated DOI use across different cases is tracked by dependency blocks. All three original SHA-256 manifests passed. The frozen panel and pinned matcher were individually hashed before execution. Source metadata provenance, including registered source identity, URL, captured time and raw snapshot SHA-256, is in records.json.

## 2. Experimental method

The experiment follows the earlier [proposed paired replay](source_records/crossref-expansion-v1/EXPERIMENT_DESIGN.md). The matcher revision is `e26567fb9a9e478e98fa63e5b74e15b095802341`. Its exact file bytes matched the current main checkout at `2bb032e35efa72c766731d12e8ef20eac3f88b7c`. The production `MultiAPIFetcher._deduplicate` implementation is invoked directly on the frozen case records. Python 3.11.9 and requests 2.34.2 were used. No search API call, abstract filter, threshold selection or fuzzy augmentation occurs in this offline grouping-mechanism replay.

- A carries observed Crossref `crossref_relation` fields as retrieved. DataCite and arXiv records retain actual source identity and no fabricated Crossref relationships.
- B omits every `crossref_relation` field. Input equality after removing the field, case membership, record IDs, order and source identity are verified. No evidence or adjudication labels are passed into the matcher.
- The predicted positive pair set comes from actual group-induced links, including links between each representative and its duplicate records. The approved scored pair universe remains fixed. Accepted relationship edges and edges to unavailable endpoints are separate diagnostics.
- TP, FP, FN and TN count labelled pair decisions. Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN). Undefined denominators are reported as em dashes. False merge rate is FP/(FP+TN). The core panel uses version positives and ordinary hard negatives. Archival and ancillary results are retained as distinct scope-specific diagnostics, with a clearly labelled all-eligible summary.
- The authority cutout excludes the 20 first-pass comparisons from metric denominators while preserving their original case context and identical A/B inputs.

## 3. Main results

**Table 1. Paired final group-induced metrics**

| Scope | Condition | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Primary: 46 version positives / 8 ordinary negatives | A | 23 | 0 | 23 | 8 | 1.000 | 0.500 | 0.667 |
| Primary | B | 0 | 0 | 46 | 8 | — | 0.000 | 0.000 |
| Supervisor + Round 2 authority cutout | A | 15 | 0 | 15 | 4 | 1.000 | 0.500 | 0.667 |
| Supervisor + Round 2 authority cutout | B | 0 | 0 | 30 | 4 | — | 0.000 | 0.000 |
| All eligible diagnostic comparisons | A | 25 | 1 | 25 | 13 | 0.962 | 0.500 | 0.658 |
| All eligible diagnostic comparisons | B | 0 | 0 | 50 | 14 | — | 0.000 | 0.000 |

The A condition found 23/46 core positive links, covering 23/39 positive-work cases. The B condition found none because both records in every scored comparison have distinct valid DOIs. The frozen matcher uses explicit isolated preprint relationships to bridge distinct DOIs. It reserves exact-title and author matching for comparisons where DOI evidence permits that route.

![Figure 1. Paired precision, recall and F1 with dependency-block bootstrap intervals.](figure1_paired_performance.png)

**Table 2. Scope-specific outcomes**

| Scope | Positive/negative count | A correct | A errors | B correct | B errors |
|---|---:|---:|---:|---:|---:|
| Version positives | 46 | 23 TP | 23 FN | 0 TP | 46 FN |
| Ordinary negatives | 8 | 8 TN | 0 FP | 8 TN | 0 FP |
| Archival/retrospective positives | 4 | 2 TP | 2 FN | 0 TP | 4 FN |
| Ancillary negatives | 6 | 5 TN | 1 FP | 6 TN | 0 FP |

Ordinary false merge rates were 0/8 in both conditions, and the six ancillary pairs yielded 1/6 false merges in A versus 0/6 in B. The archival stratum gave 2/4 recall in A and 0/4 in B. The combined diagnostic false merge rate was 1/14 in A and 0/14 in B.

![Figure 2. Outcomes by comparison category, with bar labels giving exact counts.](figure2_scope_outcomes.png)

**Table 3. Relationship and registry diagnostics across all eligible comparisons (A)**

| Deposit status | Positives | Negatives | TP | FP | FN |
|---|---:|---:|---:|---:|---:|
| Direct observed Crossref edge | 39 | 6 | 25 | 1 | 14 |
| No direct edge, mixed registry | 11 | 7 | 0 | 0 | 11 |
| No direct edge, Crossref-only | 0 | 1 | 0 | 0 | 0 |
| Conflict in incident relation edges (overlapping flag) | 14 | 5 | 0 | 0 | 14 |

The mixed-registry class includes 19 eligible comparisons overall because R2-A05 itself carries a direct Crossref claim to the DataCite Zenodo record. Its accepted link belongs in the direct-edge row above. One eligible positive (R2-S01) has an empty author roster in a frozen endpoint capture and was still merged through an isolated relationship.

## 4. Case coverage, abstentions and errors

| Case diagnostic | A | B |
|---|---:|---:|
| Cases | 53 | 53 |
| Cases with any merge | 26 | 0 |
| Positive cases with an identified positive merge | 25/43 | 0/43 |
| Baseline multi-claimant cases | 10 | 10 |
| No-merge outcomes in the baseline multi-claimant cohort | 10 | 10 |
| Active relationship-conflict abstentions | 10 | 0 |
| Raw directed relation edges across cases | 52 | 0 |
| Accepted edges | 28 | 0 |
| Accepted edges with both endpoints fetched | 26 | 0 |
| Raw edges with at least one unfetched endpoint | 7 | 0 |
| Unlabelled predicted final pairs | 0 | 0 |

The ten multi-claimant cases comprise five manuscript cases (A07, A14, A19, social-footprint, streetscape), three ancillary families (A25, A26, A28), and two archival cases carrying claims to DOI aliases (A30 and A32). These are distinct claimant configurations, and the evidence shows multiple versions or aliases in several instances. All ten remain unmerged in A as the isolated-edge guard rejects conflicting incident edges. B also leaves them separate after masking, with no active relationship-conflict gate. Five primary manuscript cases account for twelve missed core positives. The other eleven core misses are the five Round 1 and six Round 2 arXiv/DataCite manuscript pairs without a direct Crossref edge. This accounts for all 23 primary false negatives. The additional two archival false negatives involve alias claims.

The sole false merge was **A27**, DOI 10.2337/figshare.27068230 and journal DOI 10.2337/ds24-0025. The captured Figshare record is deposited as posted-content with an isolated is-preprint-of claim. The supervisor evidence identifies it as supplementary material rather than a manuscript version. Condition A accepts the deposit-based edge, merging the ancillary object with the article. Condition B removes the claim and yields separate groups. This demonstrates the risk of relying on an incorrectly typed or asserted relationship.

A29 is explicitly reported as ancillary, with a failed endpoint, and remains outside the scored universe. Unresolved A31, C-A31-1 and R2-A08 likewise contribute no TP/FP/FN/TN. The complete decision and rationale trace appears in eligibility_ledger.csv, and all individual final outcomes and relation diagnostics appear in pair_predictions.csv, group_assignments.csv and relation_diagnostics.csv.

## 5. Paired dependency-block uncertainty

For each scope, sample the observed distinct dependency blocks with replacement, preserving all scored comparison rows within the selected block and evaluating both conditions on the identical resampled blocks. Use 4,000 draws with the fixed seed 20261218. Report the percentile interval between the empirical 2.5th and 97.5th percentiles of the paired difference A − B.

| Scope | Blocks | Δ recall (95% interval) | Δ F1 (95% interval) |
|---|---:|---:|---:|
| Primary | 34 | 0.500 [0.333, 0.700] | 0.667 [0.500, 0.824] |
| Supervisor + Round 2 | 22 | 0.500 [0.303, 0.760] | 0.667 [0.465, 0.864] |
| All eligible | 42 | 0.500 [0.339, 0.683] | 0.658 [0.500, 0.800] |

Masked precision is undefined in all bootstrap draws, so the precision difference interval is undefined. Primary observed precision gives a degenerate [1,1] bootstrap interval because no observed primary block contains a false positive. The zero false-merge rate in primary also has a degenerate interval among draws containing negative pairs. Five of 4,000 draws had no negative pairs and were undefined for this rate. These empirical intervals do not estimate the probability of unobserved errors. Tiny ancillary, archival and negative subsets are presented as exact counts.

![Figure 3. Original-minus-masked paired score differences and percentile intervals.](figure3_paired_uncertainty.png)

## 6. Methodological limitations

- Round 2 is an author-accepted **single-reviewer** assessment produced by an AI assistant, with individual evidence rationales retained in the completed workbook. A second independent reviewer or inter-reviewer agreement statistic is unavailable. The earlier first-pass Round 1 links likewise have independently sourced support and lack individual supervisor adjudication. The authority-specific cutout yields the same primary point estimates, although its uncertainty is wider.
- The selected discovery panel is deliberately enriched for explicit relationships, missing-edge arXiv examples, competing claimants and hard contrasts. The empirical scores and intervals are conditional on these cases and cannot estimate population precision, recall or prevalence.
- Eight ordinary negatives represent only six independent contrast blocks. Zero observed ordinary false merges therefore gives limited evidence about wider false-merge rates.
- Publication copies and supplements exercise separate object roles. Alias elimination preserves original relationship claims in A, including claims to unfetched aliases, which may cause abstention by design. A05 chronology remains uncertain, and A29 endpoint metadata remain unavailable. The frozen evaluation uses only the available captured metadata.
- The author-provided Round 1 supervisor decisions remain authoritative. The source-backed Round 2 dispositions were accepted by the author for this analysis. The original sampling protocol called for two independent reviewers; this departure is documented explicitly.
- The historical grouping mechanism is examined offline, without the abstract filter, live retrieval, Cora threshold-tuned lexical methods or fuzzy augmentation. Its observed performance pertains to the pinned DOI-aware mechanism.

## 7. Conclusion

On the expanded primary diagnostic panel, original Crossref relations recover half of the 46 eligible version pairs and produce no observed ordinary hard-negative false merge. Removing the relations eliminates every final merge. Multi-claimant suppression explains twelve core misses, and absence of direct Crossref edges explains the remaining eleven. The ancillary false merge demonstrates a concrete failure from a misclassified deposit. The wider panel contains 50 independently evidence-supported same-work pairs, including archival copies, while the strict version-pair target remains below 50. These findings support a mechanism-specific claim about the frozen matcher in the selected panel.

The dataset, code projection, conditions, execution outputs, tables and figures are covered by SHA-256 checksums. The replay used the pinned production source verbatim. Original discovery and review artifacts are preserved. No additional discovery or production changes were performed.
