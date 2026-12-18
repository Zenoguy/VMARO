# Cora development-only threshold validation

**Paper 121, FXAIDS 2027 · Protocol v1 · Development phase complete**

The selected cutoffs are **0.50 character TF-IDF**, **0.50 token Jaccard**, and **0.65 affirmative hybrid**. This phase estimates performance on the development partition used for selection. Generalization to the held-out works is pending explicit approval and execution.

## Method and split integrity

The protocol was saved and checksummed before executing the new grid. The run used the revised experiment commit `e26567fb9a9e478e98fa63e5b74e15b095802341` in a separate detached worktree. Main remained at `2bb032e35efa72c766731d12e8ef20eac3f88b7c`. The Task 2 baseline artifacts and dataset inputs were read in place.

The preparation step verified the two source fingerprints and the frozen split manifest, reconstructed the gold connected components, and independently reproduced the seed-42 work allocation. It confirmed 783 development records from 56 works with 11,572 positives and 512 held-out records from 56 works with 5,612 positives. There are zero shared record IDs or reference works. The only record fields passed to scoring were development fields, with gold restricted to development too. Hashing and split integrity checks used both partitions' IDs and gold connectivity. Those checks supplied no held-out titles, features, similarities or scores to model fitting or selection.

The 783 development records define 306,153 unordered candidate pairs for metric accounting. Character TF-IDF used the archival scikit-learn comparator fitted on development titles. Token Jaccard used the archival token-set comparator. The hybrid used the revised repository's development-fitted IDF, DOI-free candidate generation, fixed 0.55 cosine floor, fixed +0.10 author bonus, mandatory author or publication evidence, and the comparable-first-author conflict veto. It preserved production seeds and the original all-cross-pairs augmentation. The only swept hybrid parameter was the final acceptance cutoff.

## Development results

Thresholds from 0.50 to 0.95 were evaluated in 0.05 increments. Selection used exact direct pairwise F1 fractions, then higher precision, then higher cutoff. The complete CSV and JSON contain 30 direct grid rows, ten hybrid grouping rows, and two fixed baseline rows.

| Method and scope | Cutoff | TP | FP | FN | Precision | Recall | F1 | B³ F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Character TF-IDF, direct | **0.50** | 11,117 | 2,311 | 455 | .827897 | .960681 | **.889360** | |
| Token Jaccard, direct | **0.50** | 11,000 | 2,300 | 572 | .827068 | .950570 | **.884529** | |
| Affirmative hybrid, direct | **0.65** | 9,333 | 2,079 | 2,239 | .817823 | .806516 | **.812130** | |
| Affirmative hybrid, group-induced | 0.65 | 8,748 | 1,986 | 2,824 | .814980 | .755963 | .784363 | .839419 |
| Exact normalized title, direct | Fixed | 9,012 | 1,944 | 2,560 | .822563 | .778776 | .800071 | |
| Revised production seeds, group-induced | Fixed | 7,199 | 1,722 | 4,373 | .806972 | .622105 | .702581 | .767863 |

- Character TF-IDF at 0.50 leads the next-best grid point, 0.55, by roughly 0.00059 F1. Compared with 0.80, 0.50 adds 1,019 TP and 128 FP.
- Token Jaccard at 0.50 leads 0.55 by about 0.00505 F1. Compared with 0.80, 0.50 adds 1,489 TP and 239 FP.
- The hybrid has identical direct TP, FP, FN and precision at 0.50, 0.55, 0.60 and 0.65. The higher-threshold tie-break selects 0.65. All four cutoffs also have the same group metric counts. At 0.65 there are 112 output groups and B³ precision/recall of .875266/.806392. Grouped diagnostics did not determine the cutoff.

## Historical exploratory comparison

| Method | Cutoff | New development F1 | Historical full-corpus F1 |
|---|---:|---:|---:|
| Character TF-IDF | 0.50 | .889360 | .832933 |
| Character TF-IDF | 0.80 | .846686 | .795827 |
| Token Jaccard | 0.50 | .884529 | .817185 |
| Token Jaccard | 0.80 | .821898 | .773692 |

Both protocols show higher F1 at 0.50 than 0.80 for these lexical comparators. The historical TF-IDF fit and scores used full Cora, while this phase fitted and scored within the work-disjoint development partition. Score changes combine sample and fit differences. The hybrid's 0.65 development grouping row reproduces the archived development operating-point counts. There is no comparable archived full-corpus hybrid sweep. Historical inputs were read by the plotting step after the development configuration was frozen.

## Development error review

The examples in `development_errors.json` are the first five ascending record-ID pairs per error class at the selected cutoffs. They illustrate observed errors and do not estimate the prevalence of error mechanisms.

- **Identical titles across supplied reference works.** Cora IDs 129 and 137 are in different gold components but both say “a general lower bound on the number of examples needed for learning.” Both lexical scores are 1.0, and the hybrid eligible edge scores about 1.10. This counted as an FP against the supplied labels. Raising the threshold within the grid cannot separate that lexical pair. No adjudication or label change was made.
- **Very different titles within a gold work.** IDs 93 and 99 are in the same reference work but read “improving performance in neural networks using a boosting algorithm” and “pattern classification and scene analysis.” Both lexical scores are zero, and the pair has no eligible affirmative edge. This demonstrates dependence on the supplied title and gold relationship.
- **Tokenization and title variation.** Jaccard assigns about 0.364 to gold pair 93 and 113, where one citation says “boosting performance in neural net-works.” Word-set overlap remains low despite topic similarity. The selected Jaccard setting misses that pair.
- **Evidence restriction and grouping affect recall.** IDs 93 and 101 have an identical title and share a gold work, but have no eligible affirmative edge. At the selected cutoff, the hybrid's grouped TP count is 585 lower and FP count 93 lower than its direct counts. These are net differences between decision protocols. Seeded and complete-link groups must be evaluated separately from individually accepted edges.

## Limitations and evaluation freeze

The two lexical winners lie on the lower grid boundary. The TF-IDF lead over 0.55 is narrow. The hybrid's low cutoffs are evaluated conditional on the fixed raw-cosine candidate floor, so the observed plateau does not establish equivalence if candidate generation were changed. Pair observations share records and reference works. The development F1 values are selection-set estimates, with no new estimate for unseen works yet. The split has appeared in prior reported analyses and the full-corpus exploratory sweep is known, so a future evaluation should disclose that prior exposure.

The selected configuration is read-only and checksum-pinned. It records the exact method options, selected cutoffs and development metrics, input SHA-256s, partition fingerprints, code commit and runner checksum. The held-out stage remains unexecuted. The next action after explicit approval is a single replay of the frozen operating points on the held-out reference works.

## Reproduce the development phase

`run.sh` records the exact command flow and resolves the Task 2 venv and the attached detached research worktree. It requires a fresh output destination for another run so the locked evaluation configuration cannot be overwritten. The development experiment ran under Python 3.11.9 with NumPy 2.2.4, SciPy 1.16.1 and scikit-learn 1.7.1. Plots were generated separately using Matplotlib 3.11.2 from fresh CSV/JSON and the archived exploratory CSV.
