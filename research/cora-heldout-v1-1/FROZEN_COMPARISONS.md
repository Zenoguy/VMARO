# Fixed Cora held-out evaluation conditions

Task 5 authorizes one evaluation of these fixed conditions on the frozen work-disjoint evaluation partition. The original full-corpus lexical sweep included these records, and earlier baseline work also reported some results on this split. This is a frozen, work-disjoint held-out partition evaluation with historical full-corpus exploratory exposure.

| Condition | Cutoffs |
|---|---|
| Published archival lexical operating point | Character TF-IDF 0.80, token Jaccard 0.80 |
| v1 selected | Character TF-IDF 0.50, token Jaccard 0.50 |
| v1.1 selected | Character TF-IDF 0.475, token Jaccard 0.450 |
| Development-frozen affirmative hybrid | 0.650 |
| Original production matching | Historical matcher at 57cdb319ffa411cbd8ad6b05f2a7d78e79655166 with Cora titles and blank DOIs |

Original production means the historical matcher specified as original in the baseline replay. The revised matcher at e26567f supplies the hybrid's existing production seed groups. Previously published or archived revised production rows can be cited as context with their scope and revision identified.

For the fixed lexical conditions, the scikit-learn character TF-IDF fit uses the checksum-pinned development titles only. Transform held-out titles, clip cosine to [0,1] and round to 12 decimals. Jaccard has no fitted state. Direct pairs are the unordered evaluation pairs with score at or above the given threshold. For grouping diagnostics use the existing complete-link routine as in v1.1, sorting by score and by record ID on ties, and include singleton records. Hybrid direct pairs are the output of the fixed candidate generator and affirmative gate. Hybrid groups retain production seeds and all-cross-pairs augmentation. Original production direct decisions invoke the historical matcher on pairs. Its grouped results use the historical replay's normalized-title buckets and verify the representative IDs against the matcher. Pair FP/FN in the group table mean incorrect predicted pair links and missed gold relationships.

Resample the 56 held-out reference works with replacement for 4,000 paired replicates, seed 20261218. For direct and group-induced precision/recall/F1, hold predictions and model fit fixed. Weight within-work pairs by the work multiplicity and cross-work pairs by the product of the two multiplicities. Compute percentile 95% intervals. Lexical contrasts are v1 minus .80, v1.1 minus .80, and v1.1 minus v1 within method on the same replicates. B³ intervals reweight the per-record overlap contributions from the fixed partitions by reference-work multiplicity and compute the harmonic mean of each replicate's B³ precision and recall. These are conditional intervals. They do not simulate model refits or regroup records in a new corpus.

Error review is descriptive. Record deterministic examples and rule-based flags for title similarity across gold work boundaries, comparable author conflicts, missing evidence, version wording, numbered parts and edges added or lost by grouping. Flags can overlap and do not adjudicate whether a benchmark reference relationship is right. Every DOI is blank in the Cora projection, so DOI-based errors are not identifiable.
