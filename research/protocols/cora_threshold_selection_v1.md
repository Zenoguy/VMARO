# Cora threshold selection protocol v1

## Scope and frozen inputs

This protocol is saved before computing any new development threshold scores. Paper 121's full-corpus sweep is historical exploratory evidence. It will appear only in post-selection comparisons. The paper's prior held-out results are already known, so any future evaluation on the same split should be described as a frozen-protocol replay on held-out works, with prior exposure disclosed.

- Main baseline commit `2bb032e35efa72c766731d12e8ef20eac3f88b7c`.
- Revised experiment and production code `e26567fb9a9e478e98fa63e5b74e15b095802341` in an isolated detached worktree. Historical matcher `57cdb319ffa411cbd8ad6b05f2a7d78e79655166`.
- `cora.csv` SHA-256 `587c8ce5a1d4c2b4c6db1185f5eed7cda89ce0750edf217f2345c9ac6fb056a1`.
- `cora_gt.csv` SHA-256 `a51bfcd6c2a7cc829177bc38e466516e195def5996c50b81b83b3e0080bbc453`.
- Frozen `cora-split.csv` SHA-256 `ed6ee497ee5bf7007493c6b10cd88b4daf320be0bf344d00dea3ed3e53e63fb1`. Split seed 42. Verify all reference components from the gold edges, manifest membership, 56 works per side, 783/512 records, 11,572/5,612 positives, and zero record/work overlap before scoring. Split fingerprints will hash sorted ASCII record IDs, one per line with a final newline.
- The scoring process receives a development-only projection. The preparation process may read the frozen files to verify fingerprints, IDs and gold split membership and extract development rows. No held-out text, score vectors, or predictions enter scoring, error analysis, or selection.

## Methods and operating points

Evaluate every threshold in `0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95` independently for each method. All decisions use score at or above threshold. Scores across methods use different definitions.

| Method | Frozen implementation and fitting | Grouping |
|---|---|---|
| Character TF-IDF | Archival `reproduction/compare.py:88–93` and `evaluate.py:38–40`. NFKC, casefold, strip punctuation, collapse whitespace, scikit-learn character 3–5 grams, smoothed IDF, raw term count, L2 norm, float64 cosine rounded to 12 decimals. Fit vocabulary and IDF on the 783 development titles only. | Paper lexical comparator reports direct decisions. |
| Token Jaccard | Archival `reproduction/compare.py:78–85`. NFKC plus casefold, regex word-token sets and intersection/union. Empty union scores zero. No fitted state. | Paper lexical comparator reports direct decisions. |
| Affirmative evidence hybrid | `scripts/cora_fuzzy_experiment.py:18–79` and `scripts/madi_fuzzy_grouping.py:38–111`. Fit the existing character 3–5 gram model on development titles in ascending ID order. Preserve the DOI-free projection, author parsing, corroboration and venue/year/pages evidence, first-author conflict veto, +0.10 compatible-author bonus, 1e-12 cutoff tolerance, and original 0.55 raw-cosine candidate floor. Vary only the final affirmative score cutoff. | Direct scoring uses affirmative candidate edges. Separately retain revised production seed groups and apply the unchanged all-cross-pairs augmentation. Report group-induced pair metrics, group count, and record-averaged B³ P/R/F1 including singleton records. |
| Exact normalized title and revised production | Fixed context rows using the archival exact comparator and the hybrid's revised production seed groups. They have no tunable similarity threshold. | Exact is a direct context row. Production seeds are a grouped context row. |

The 0.55 raw-cosine floor is trusted as part of the existing hybrid candidate generator. At final hybrid cutoffs below 0.65 it censors some pairs that could have cleared the final score threshold if exposed, including below-floor author-supported edges. The full grid is valid **conditional on that fixed candidate pool**. Interpret any plateau or selected low cutoff accordingly. Do not lower the floor, retune bonuses, add the MaDI numbered-part veto, or reuse previously tuned alternative evidence parameters.

## Selection and diagnostics

The pair universe is every unordered pair of distinct development IDs for lexical and metric accounting. Gold positives are the supplied within-development edges. For each threshold report TP, FP, FN, precision, recall and F1, with precision undefined if no pairs are predicted. Select per method by maximum **direct** pair F1, then higher direct precision, then higher threshold. Compare exact fractions for tie-breaking. For the hybrid, grouped performance is diagnostic and cannot change the selection.

Record selected-threshold errors by development record pair, gold work IDs, titles and available generating similarity score. Separate direct FP/FN from hybrid group-induced FP/FN. Use deterministic ascending-ID samples and report total errors. Grouped metrics and error review may describe limitations without reopening the threshold choice. Compare the selected lexical and shared-cutoff results against the archived full-corpus sweep after selection as descriptive context. No full-corpus hybrid threshold sweep will be inferred.

## Holdout and freeze

The development phase finishes when the development artifacts and the machine-readable held-out configuration are written and checksummed. Record the commit, runner hash, dependency versions, model options, split seed, input hashes, partition fingerprints, and chosen thresholds. Freeze the configuration read-only and record its SHA-256. No held-out evaluation, preprocessing fit on held-out data, threshold comparison, or held-out error review will run in this phase. A future explicitly authorized evaluation may transform the held-out records with development-fitted state and score the locked operating points once.
