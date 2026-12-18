# Reference-work uncertainty

All intervals use **4,000 paired bootstrap replicates**, sampling 56 held-out **reference works** with replacement and seed **20261218**. For direct and group-induced pair metrics, a pair within work i gets weight kᵢ, and a pair across works i and j gets weight kᵢkⱼ, using the work multiplicities k. This preserves the contributions of pairs that share a work without independently resampling individual links. Precision, recall and F1 are recomputed from the weighted confusion counts. B³ resamples the fixed per-record overlap contributions with work multiplicities, then computes the F1 of each replicate's mean precision and recall. Each interval uses the 2.5th and 97.5th percentiles. The paired contrasts reuse each draw across the compared cutoffs. All contrasts below had 4,000 valid draws.

| Direct F1 contrast | Difference | 95% percentile interval |
|---|---:|---|
| TF-IDF .500 − .800 | +.001678 | [−.028777, +.029018] |
| TF-IDF .475 − .800 | −.001802 | [−.039948, +.028388] |
| TF-IDF .475 − .500 | −.003479 | [−.028471, +.003764] |
| Jaccard .500 − .800 | +.055219 | [+.026795, +.108569] |
| Jaccard .450 − .800 | +.055252 | [+.026826, +.108572] |
| Jaccard .450 − .500 | +.000033 | [−.000200, +.000311] |

The direct Jaccard gain at .450 over .800 is positive throughout the conditional interval. The incremental difference from .500 is very small and its interval spans zero. All three TF-IDF direct contrasts span zero. The v1.1 minus v1 Jaccard grouped contrast is +.001640 with interval [.000000, +.006663]. Its B³ F1 contrast is +.001612 with interval [−.000009, +.005539]. TF-IDF has zero reported paired differences for both grouped F1 and B³ F1 between .475 and .500 on these draws.

These intervals are conditional on this Cora partition, trained representations and frozen predicted partitions. No model is refitted and no new clustering is performed inside replicates. Large works can dominate pair counts. The intervals do not capture different datasets, label uncertainty, threshold selection uncertainty, or bias introduced by earlier exploratory exposure. Multiple reported comparisons are descriptive and the intervals are not multiplicity-adjusted. See `uncertainty.json` for interval coverage across every condition, metric and evaluation framework.
