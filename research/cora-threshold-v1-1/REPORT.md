# Cora threshold boundary investigation · v1.1

**Development-only conclusion.** The grid-boundary issue is resolved on the amended grid. Character TF-IDF selects **0.475** and token Jaccard **0.450**, both interior points. The affirmative hybrid retains **0.650**. These selections use development data and provide no new estimate for unseen works.

The amendment was saved and checksummed before new labelled scoring. The run used the existing development-only artifact with 783 records from 56 works and 11,572 positive pairs. It reverified its record-ID hash against v1 and checked gold edges against reference-work membership. The runner did not open the full Cora data or any held-out rows or labels. Main was `2bb032e35efa72c766731d12e8ef20eac3f88b7c`. Experiment code was `e26567fb9a9e478e98fa63e5b74e15b095802341` in the separate v1.1 worktree. All v1 deliverable hashes, including its original configuration and checksum file, passed before and after execution.

## Cutoff selection and effect

| Method | v1 cutoff | v1.1 cutoff | TP / FP / FN at v1.1 | Precision | Recall | Direct F1 | F1 change vs v1 |
|---|---:|---:|---|---:|---:|---:|---:|
| Character TF-IDF | .500 | **.475** | 11,118 / 2,312 / 454 | .827848 | .960767 | .889368850 | +.000008850 |
| Token Jaccard | .500 | **.450** | 11,052 / 2,306 / 520 | .827369 | .955064 | .886642599 | +.002113812 |
| Affirmative hybrid | .650 | **.650** | 9,333 / 2,079 / 2,239 | .817823 | .806516 | .812130178 | .000000000 |

Direct F1, then precision, then higher threshold determined selection. The TF-IDF gain is numerically positive but changes just two pair decisions and is practically negligible here. Jaccard gains 52 true positives and six additional disagreements. Its 0.475 and 0.500 rows tie at F1 .884529, while 0.425 falls to .863342. TF-IDF falls to .877279 at 0.450, below the new winner. No v1 0.525 row existed. The nine actual v1 rows above 0.50 per method start at 0.55 and were retained and independently verified. No intermediate upper-grid results were fabricated.

### Original 0.50 versus 0.55 comparison

| Method | Additional TP at 0.50 | Additional FP at 0.50 | Direct F1 difference | 95% paired reference-work bootstrap interval |
|---|---:|---:|---:|---:|
| Character TF-IDF | 14 | 1 | +.000587 | [.000056, .001328] |
| Token Jaccard | 112 | 0 | +.005046 | [.000382, .011596] |

The comparison suggests little practical difference for TF-IDF and a more material development recall benefit for Jaccard at 0.50. No decision-cost or equivalence margin was specified. The intervals use 4,000 paired resamples of the 56 reference works with seed 20261218. Each within-work pair receives the work multiplicity. Each cross-work pair receives the product of the two work multiplicities. Models and scores stay fixed. This accounts for shared work membership under the stated weighting scheme and is conditional on the current development scores and the original split. It does not account for IDF refitting, threshold-selection variability, or future domain and split changes. It does not treat the pair count as an independent sample size.

## Grouping diagnostics

V1 lexical decisions were direct edges. V1.1 also ran the repository's existing complete-link method as a separate diagnostic. An accepted chain does not collapse into one group unless all required cross-group edges pass. At these settings, group-induced pairs are a subset of direct lexical edges. F1 can still rise when the removed edges are disproportionately false positives. Grouped scores and B³ play no role in selection.

| Method at selected cutoff | Group TP / FP / FN | Group precision | Group recall | Group F1 | B³ P / R / F1 | Groups | Singletons |
|---|---|---:|---:|---:|---|---:|---:|
| TF-IDF .475 | 10,994 / 2,312 / 578 | .826244 | .950052 | .883833 | .865383 / .966359 / .913088 | 56 | 15 |
| Jaccard .450 | 10,372 / 2,252 / 1,200 | .821610 | .896301 | .857332 | .866653 / .920713 / .892865 | 63 | 17 |
| Hybrid .650 | 8,748 / 1,986 / 2,824 | .814980 | .755963 | .784363 | .875266 / .806392 / .839419 | 112 | 60 |

Both lexical comparators scored all **306,153** unordered pairs at every cutoff. The metrics files contain distinct direct and grouped rows and the pair, group and singleton counts. The plot's vertical line or open circle denotes the original 0.50 boundary.

## Score distributions and development errors

The archival character model yields L2 cosine scores clipped to [0,1] and rounded. The token comparator yields intersection over union on normalized sets. Both generate every pair before thresholding. On this split, median non-gold scores are **.024225 TF-IDF** and **.058824 Jaccard**, whereas the median gold score is **1.0** for both. Complete separation is impossible with a scalar threshold on these scores. There are **1,944 TF-IDF** and **1,902 Jaccard** non-gold pairs scoring exactly 1.0. At .200 the direct FP counts rise to **13,357** and **29,792**, respectively. The distribution file stratifies scores by gold relation with grid-aligned histograms and quantiles.

- **TF-IDF gained one gold match.** Records 266 and 267 are in the same reference work. The titles “selective sampling using the query by committee algorithm” and “accelerating learning using query by committee” scored .484227 and entered at .475.
- **TF-IDF gained one non-gold match.** Records 1112 and 1154 both refer to “inference of finite automata using homing sequences” with different trailing publication text. They are in different supplied reference works and scored .490100. The discrepancy is scored as an FP under the fixed gold.
- **Jaccard gained some abbreviated or noisy titles.** Gold records 93 and 120 scored .454545 on variants of “boosting performance in neural networks.” Non-gold records 491 and 511 also scored .454545 on variants of “equivalence of models for polynomial learnability,” illustrating ambiguity near the cutoff. The JSON lists deterministic samples from both added errors and recovered gold pairs. No additional adjudication was performed.

## Hybrid plateau mechanism

The unchanged raw-cosine candidate floor of **.55** emitted **13,413** candidates. The unchanged conflict veto and affirmative gates left **11,412** edges. Among them, **11,201 author-supported** edges had minimum final score **.661205**. The floor plus +.10 author bonus puts such edges at approximately .65 or higher by construction. **211 publication-only** edges could in principle score between .55 and .65 but had an observed minimum of **.821563**. There were zero eligible edges below .65. This combines a structural constraint on author-supported edges with an empirical score gap for publication-only edges.

At .50, .55, .60 and .65, the accepted edge sets, final group partitions, and induced pair sets were exactly identical. Both direct and grouped metrics are consequently stable. The .65 edge set also matched the frozen repository's original affirmative scorer exactly. No evidence gate, floor, production logic, or selected hybrid threshold changed.

## Evidence and next gate

- `outputs/expanded_threshold_metrics.csv` and `outputs/expanded_threshold_metrics.json` contain the expanded and retained lexical rows.
- `outputs/score_distributions.json`, `outputs/paired_work_bootstrap.json`, `outputs/hybrid_plateau.json`, and `outputs/development_errors.json` contain the supporting analyses.
- `outputs/f1_threshold.png` and `outputs/precision_recall.png` distinguish expanded direct, v1 direct, and complete-link diagnostic series.
- `outputs/selected_threshold_configuration.json` is read-only and SHA-256-pinned by `outputs/configuration.sha256`. It retains the v1 input and split fingerprints and points back to the original configuration checksum.
- `run.sh` records the scoring command. `plot_boundary.py` produces the charts from the frozen output. The existing Python 3.11.9 research environment supplied the archival scorers.

The amended development selection is complete. Held-out testing remains pending explicit approval.
