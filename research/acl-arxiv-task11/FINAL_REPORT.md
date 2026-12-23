# Final ACL/arXiv expanded evaluation
Task 11 | VMARO research evaluation | 20 December 2026

**Approved sample:** 25 additional positive pairs, 11 singleton works, 12 held. **Combined:** 49 positive pairs.

## 1. Approved cohort and provenance

The final expansion contains 25 same-work pairs and 11 singleton works. The combined pool has 111 records, 62 distinct works and 49 positive version pairs across four proceedings. This expands the original fixed collection by 25 positive pairs. All 12 held candidates, including EMNLP 2024.165, are excluded from every score.

The recommendation CSV matched all 48 candidate IDs and every original field. The author separately reviewed NAACL 2024.317, .393 and .132 as same work and EMNLP 2024.165 as held. The complete reconciled 25/11/12 collection was then explicitly approved in chat on 20 December 2026. The remaining 44 decisions reflect collectively approved AI-assisted recommendations. No independent second human audit was documented.

The original cohort remains the archived NAACL 2025 input with its original SHA-256. The expansion uses only original Task 10 captures from ACL 2023, EMNLP 2024 and NAACL 2024. No further candidate discovery was conducted. All 111 record identifiers and observed DOI roots are unique; original and expanded work IDs are disjoint. Across different work IDs the highest normalized title similarity is 0.655, and across cohorts it is 0.530. The Task 10 prior-dataset reserve was also screened. These checks establish identifier and title screen disjointness conditional on approved work identities.

| Collection | Records | Works | Positive pairs | Cross-source pairs | Different-work pairs |
| --- | --- | --- | --- | --- | --- |
| Original NAACL 2025 | 50 | 26 | 24 | 624 | 600 |
| Expansion | 61 | 36 | 25 | 900 | 875 |
| Combined | 111 | 62 | 49 | 3038 | 2989 |
| ACL 2023 | 25 | 14 | 11 | 154 | 143 |
| EMNLP 2024 | 20 | 12 | 8 | 96 | 88 |
| NAACL 2024 | 16 | 10 | 6 | 60 | 54 |

## 2. Detection results

With missing arXiv DOIs, the revised matcher recovered 24/25 expanded positives (recall 96.0%), and 47/49 combined positives (95.9%). With distinct unlinked DOIs it recovered 0/25 expanded and 0/49 combined positives. The original archived pair counts and cap summaries were reproduced exactly.

Both conditions retain ACL DOI values. For missing DOI, the arXiv DOI is withheld from matcher input. For distinct unlinked DOI, each approved preprint retains its observed DataCite DOI and the publication retains its observed ACL DOI. No relationship edge, publication comment or adjudication label is used as a matching feature. The originally supplied author projection uses first author only. All matching was offline against pinned historical and revised implementations, with no threshold changes.

TP, FP and FN below are cross-source pairs from pooled revised groups. Precision is undefined when there are zero predicted positives. Direct-pair and within-source diagnostics are retained in the bundle. Recall intervals are Wilson 95% intervals with one positive pair per approved work; they are descriptive for this selected cohort.

| Collection | DOI mode | TP | FP | FN | Precision | Recall | F1 | 95% recall interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original NAACL 2025 | Missing | 23 | 0 | 1 | 100.0% | 95.8% | 97.9% | 79.8%–99.3% |
| Original NAACL 2025 | Distinct | 0 | 0 | 24 | n/a | 0.0% | 0.0% | 0.0%–13.8% |
| Expansion | Missing | 24 | 0 | 1 | 100.0% | 96.0% | 98.0% | 80.5%–99.3% |
| Expansion | Distinct | 0 | 0 | 25 | n/a | 0.0% | 0.0% | 0.0%–13.3% |
| Combined | Missing | 47 | 0 | 2 | 100.0% | 95.9% | 97.9% | 86.3%–98.9% |
| Combined | Distinct | 0 | 0 | 49 | n/a | 0.0% | 0.0% | 0.0%–7.3% |
| ACL 2023 | Missing | 11 | 0 | 0 | 100.0% | 100.0% | 100.0% | 74.1%–100.0% |
| ACL 2023 | Distinct | 0 | 0 | 11 | n/a | 0.0% | 0.0% | 0.0%–25.9% |
| EMNLP 2024 | Missing | 7 | 0 | 1 | 100.0% | 87.5% | 93.3% | 52.9%–97.8% |
| EMNLP 2024 | Distinct | 0 | 0 | 8 | n/a | 0.0% | 0.0% | 0.0%–32.4% |
| NAACL 2024 | Missing | 6 | 0 | 0 | 100.0% | 100.0% | 100.0% | 61.0%–100.0% |
| NAACL 2024 | Distinct | 0 | 0 | 6 | n/a | 0.0% | 0.0% | 0.0%–39.0% |

![figure1 recall](figure1_recall.png)

## 3. Comparators and uncertainty

The historical matcher, DOI-only, title-only and guarded DOI + title/author comparators use the exact archived rules and the same source metadata. The primary revised protocol also records direct evidence so chaining and within-source co-grouping can be examined. The complete cross-source negatives share works and are dependent; their quadratic count is not a sample size for uncertainty.

Paired recall is calculated on the same positive works in the two DOI conditions. Ten thousand bootstrap replicates resample positive works within proceedings using seed 20261220, retaining both outcomes of each work. The exact paired sign test uses only discordant positive works and is descriptive under the evidence-conditioned selection. Bootstrap intervals quantify work-level resampling of the observed direct-pair outcomes. They do not estimate population-wide performance or recompute pool grouping; grouping is separately assessed with the original ordering perturbation.

| Collection | Rule | Missing TP/FP/FN | Distinct TP/FP/FN |
| --- | --- | --- | --- |
| Original NAACL 2025 | Revised VMARO | 23 / 0 / 1 | 0 / 0 / 24 |
| Original NAACL 2025 | Historical VMARO | 0 / 0 / 24 | 0 / 0 / 24 |
| Original NAACL 2025 | DOI only | 0 / 0 / 24 | 0 / 0 / 24 |
| Original NAACL 2025 | Title only | 23 / 0 / 1 | 23 / 0 / 1 |
| Original NAACL 2025 | DOI + title/author | 23 / 0 / 1 | 23 / 0 / 1 |
| Expansion | Revised VMARO | 24 / 0 / 1 | 0 / 0 / 25 |
| Expansion | Historical VMARO | 0 / 0 / 25 | 0 / 0 / 25 |
| Expansion | DOI only | 0 / 0 / 25 | 0 / 0 / 25 |
| Expansion | Title only | 25 / 0 / 0 | 25 / 0 / 0 |
| Expansion | DOI + title/author | 24 / 0 / 1 | 24 / 0 / 1 |
| Combined | Revised VMARO | 47 / 0 / 2 | 0 / 0 / 49 |
| Combined | Historical VMARO | 0 / 0 / 49 | 0 / 0 / 49 |
| Combined | DOI only | 0 / 0 / 49 | 0 / 0 / 49 |
| Combined | Title only | 48 / 0 / 1 | 48 / 0 / 1 |
| Combined | DOI + title/author | 47 / 0 / 2 | 47 / 0 / 2 |

| Collection | Positive works | Paired recall gain | 95% work bootstrap | Exact paired p |
| --- | --- | --- | --- | --- |
| Original NAACL 2025 | 24 | 95.8% | 87.5%–100.0% | 2.38e-07 |
| Expansion | 25 | 96.0% | 88.0%–100.0% | 1.19e-07 |
| Combined | 49 | 95.9% | 89.8%–100.0% | 1.42e-14 |
| ACL 2023 | 11 | 100.0% | 100.0%–100.0% | 0.000977 |
| EMNLP 2024 | 8 | 87.5% | 62.5%–100.0% | 0.0156 |
| NAACL 2024 | 6 | 100.0% | 100.0%–100.0% | 0.0312 |

## 4. Capped intake

At intake cap 20, the expanded pool delivers 19.865 mean distinct works with missing arXiv DOI and 17.368 with distinct unlinked DOI. The corresponding combined values are 19.914 and 18.496.

Each result uses 1,000 identical uniformly shuffled record orders, seeded 20261116. Deduplication precedes taking the first 5, 10 or 20 retained primary records. Distinct works are counted by frozen work ID. Redundant slots equal retained primary records minus distinct works. Underfilled prefixes are separately tracked, so a short result list is not counted as redundancy. Full trial distributions and raw intake and comparator baselines are included.

The reported paired gain is missing-DOI mean distinct works minus distinct-unlinked-DOI mean distinct works. Figure 3 shows the empirical 2.5th to 97.5th percentiles of the per-permutation difference. These are conditional permutation ranges, not confidence intervals for scholarly populations.

| Collection | Cap | Mean missing | Mean distinct | Gain | Redundant runs M/D |
| --- | --- | --- | --- | --- | --- |
| Original NAACL 2025 | 5 | 4.991 | 4.808 | 0.183 | 9/186 |
| Original NAACL 2025 | 10 | 9.957 | 9.137 | 0.820 | 43/651 |
| Original NAACL 2025 | 20 | 19.753 | 16.299 | 3.454 | 247/999 |
| Expansion | 5 | 4.997 | 4.861 | 0.136 | 3/132 |
| Expansion | 10 | 9.983 | 9.388 | 0.595 | 17/509 |
| Expansion | 20 | 19.865 | 17.368 | 2.497 | 135/971 |
| Combined | 5 | 4.998 | 4.925 | 0.073 | 2/75 |
| Combined | 10 | 9.982 | 9.640 | 0.342 | 18/316 |
| Combined | 20 | 19.914 | 18.496 | 1.418 | 85/830 |

![figure2 intake](figure2_intake.png)

## 5. Venue-level intake and stability

Venue-specific cap summaries have smaller work pools. A cap may exceed all available retained groups, particularly at 20, and must be interpreted with the underfilled-run counts shown below. The combined and original pools contain more possible distinct works.

Ordering stability used a separate set of 1,000 shuffles seeded 12345. A pattern is the complete set of record pairs co-grouped by the revised matcher, regardless of which representative was retained.

| Venue | Cap | Mean missing | Mean distinct | Underfilled M/D |
| --- | --- | --- | --- | --- |
| ACL 2023 | 5 | 5.000 | 4.624 | 0/0 |
| ACL 2023 | 10 | 10.000 | 8.372 | 0/0 |
| ACL 2023 | 20 | 14.000 | 13.049 | 1000/0 |
| EMNLP 2024 | 5 | 4.945 | 4.557 | 0/0 |
| EMNLP 2024 | 10 | 9.584 | 8.070 | 0/0 |
| EMNLP 2024 | 20 | 12.000 | 12.000 | 1000/0 |
| NAACL 2024 | 5 | 5.000 | 4.474 | 0/0 |
| NAACL 2024 | 10 | 10.000 | 7.748 | 0/0 |
| NAACL 2024 | 20 | 10.000 | 10.000 | 1000/1000 |

| Collection | Missing patterns | Distinct patterns |
| --- | --- | --- |
| Original NAACL 2025 | 1 | 1 |
| Expansion | 1 | 1 |
| Combined | 1 | 1 |
| ACL 2023 | 1 | 1 |
| EMNLP 2024 | 1 | 1 |
| NAACL 2024 | 1 | 1 |

![figure3 paired intake](figure3_paired_intake.png)

## 6. Interpretation, limitations and reproducibility

The study supplies new evidence across three additional proceedings and 25 newly approved same-work version pairs. Its primary inference concerns the observed DOI-condition dependence of the shipped matching implementation. It does not establish an effect of DOI absence on the overall discovery or retrieval process.

The two missing-DOI false negatives in the combined pool have distinguishable causes. EMNLP 2024.483 (arXiv 2407.15814) has identical titles but first-author family names Belem and Belém; the pinned author parser retains accents, and exact family-name agreement fails. NAACL 2025.10 (arXiv 2410.10332) differs because the ACL title begins with What the #?*! while the preprint title omits that phrase. The pinned exact-title rule fails. All approved pairs with distinct unlinked DOIs are vetoed by the DOI compatibility rule. No cross-source or within-source false positives occurred for the revised matcher in these replays.

The frame is proceedings-stratified and deterministic but selection requires an indexed OpenAlex arXiv root, available ACL/arXiv and registry evidence, matching titles, compatible author lists and sufficient metadata. These criteria favor easily discoverable versions and may inflate exact-title or author-based matching results. Non-English titles, changed titles, older identifiers, withdrawals and unindexed preprints were not exhaustively sampled. The 11 singleton records are distinct works in the approved pool; their global absence from arXiv is unestablished. No universal absence of external DOI relationships is assumed.

The 12 held cases represent excluded uncertainty, including one explicit cross-registry relation and the ambiguous EMNLP 2024.165 version chain. The positive labels reflect AI-assisted recommendation and author approval. Four cases received author review, but the remaining cases were not separately independently adjudicated. Publication and preprint metadata may change. No new candidate discovery or live production matching was performed.

The bundle includes frozen input CSVs, the approval record, complete adjudication ledger, disjointness screen, original evidence ZIP, archived original results, pinned source copies, execution scripts, pair predictions, group assignments, per-trial outputs, interval tables, vector and raster figures and environment versions. Verify SHA256SUMS before running. The original archived evaluation is rechecked against fresh original results. To repeat from the extracted bundle, run the commands in README.md.
