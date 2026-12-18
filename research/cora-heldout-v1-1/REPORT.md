# Final frozen Cora held-out evaluation

**One Work, Many Records: Bibliographic Deduplication · FXAIDS 2027 paper 121**

All eight fixed conditions completed on **512 records from 56 reference works**, with **5,612 gold positive pairs**. The evaluation set shares zero works and zero records with the 783-record, 56-work development set. The v1.1 checksum, raw data and split hashes, partition fingerprints, original and revised source commits, archived comparator files and Python dependency versions passed preflight. No thresholds were selected from the resulting scores.

This is a **frozen, work-disjoint held-out partition evaluation with historical full-corpus exploratory exposure**. The original full-corpus analysis included these records, and the prior baseline artifacts already contained results on this partition. Task 5 tested only the fixed operating points below. For this experiment the published lexical cutoffs are re-evaluated under the same development-only preprocessing as the selected cutoffs. The paper's original full-corpus scores come from their original protocol.

## Direct pairwise metrics

| Condition | Precision | Recall | F1 | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|
| Character TF-IDF .800 · published cutoff | .756106 | .821989 | .787672 | 4,613 | 1,488 | 999 |
| Character TF-IDF .500 · v1 | .726796 | .863685 | .789349 | 4,847 | 1,822 | 765 |
| Character TF-IDF .475 · v1.1 | .719189 | .866180 | .785870 | 4,861 | 1,898 | 751 |
| Token Jaccard .800 · published cutoff | .772667 | .727370 | .749335 | 4,082 | 1,201 | 1,530 |
| Token Jaccard .500 · v1 | .758642 | .856379 | .804553 | 4,806 | 1,529 | 806 |
| Token Jaccard .450 · v1.1 | .758561 | .856557 | .804586 | 4,807 | 1,530 | 805 |
| Affirmative hybrid .650 | .742879 | .697078 | .719250 | 3,912 | 1,354 | 1,700 |
| Original production `57cdb31` | .788781 | .694048 | .738389 | 3,895 | 1,043 | 1,717 |

## Group-induced pair metrics

Incorrect merges and missed duplicates below count **pair relationships**, including each pair inside a predicted group. Mixed groups separately count the output groups that span multiple reference works. The lexical diagnostic uses the existing complete-link method. The hybrid preserves revised production seeds and applies its gated augmentation.

| Condition | Precision | Recall | F1 | TP | Incorrect merge pairs | Missed duplicate pairs | Groups | Singletons | Mixed groups |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Character TF-IDF .800 | .754444 | .809159 | .780844 | 4,541 | 1,478 | 1,071 | 62 | 15 | 10 |
| Character TF-IDF .500 | .736738 | .863685 | .795177 | 4,847 | 1,732 | 765 | 47 | 7 | 11 |
| Character TF-IDF .475 | .736738 | .863685 | .795177 | 4,847 | 1,732 | 765 | 47 | 7 | 11 |
| Token Jaccard .800 | .782719 | .711867 | .745614 | 3,995 | 1,109 | 1,617 | 90 | 37 | 12 |
| Token Jaccard .500 | .762323 | .851568 | .804478 | 4,779 | 1,490 | 833 | 55 | 13 | 10 |
| Token Jaccard .450 | .762844 | .854597 | .806118 | 4,796 | 1,491 | 816 | 54 | 12 | 10 |
| Affirmative hybrid .650 | .747925 | .690485 | .718058 | 3,875 | 1,306 | 1,737 | 94 | 46 | 9 |
| Original production `57cdb31` | .788781 | .694048 | .738389 | 3,895 | 1,043 | 1,717 | 104 | 52 | 10 |

## B³ metrics

B³ averages per-record predicted/gold cluster overlap, including singletons. Its F1 is the harmonic mean of the averaged precision and recall.

| Condition | B³ precision | B³ recall | B³ F1 |
|---|---:|---:|---:|
| Character TF-IDF .800 | .858641 | .883406 | .870847 |
| Character TF-IDF .500 | .842556 | .941087 | .889100 |
| Character TF-IDF .475 | .842556 | .941087 | .889100 |
| Token Jaccard .800 | .871454 | .763299 | .813798 |
| Token Jaccard .500 | .858335 | .924152 | .890028 |
| Token Jaccard .450 | .858324 | .927647 | .891640 |
| Affirmative hybrid .650 | .871811 | .789065 | .828377 |
| Original production `57cdb31` | .881885 | .743423 | .806756 |

## Original paper and development comparison

| Lexical method | Cutoff | Historical full-corpus direct F1 | Development direct F1 | Frozen held-out direct F1 |
|---|---:|---:|---:|---:|
| Character TF-IDF | .800 | .795827 | .846686 | .787672 |
| Character TF-IDF | .500 | .832933 | .889360 | .789349 |
| Character TF-IDF | .475 | — | .889369 | .785870 |
| Token Jaccard | .800 | .773692 | .821898 | .749335 |
| Token Jaccard | .500 | .817185 | .884529 | .804553 |
| Token Jaccard | .450 | — | .886643 | .804586 |

Historical values come from the Task 2 archival comparators in `outputs/lexical/comparison_metrics.csv`. The .800 values are the paper's published operating points and .500 values are exploratory sweep rows. The historical TF-IDF fit and scoring used the full corpus. Development values come from the v1.1 development table, retaining the v1 settings. Missing historical settings were not evaluated in the paper's reported sweep. The paper's held-out affirmative hybrid row reproduces at .718058 group-induced F1 and .828377 B³ F1. The paper's paired Table 2 production row is the revised matcher at `e26567f`, with archived held-out F1 .675366 and B³ F1 .766596. The original production baseline in Task 5 is the historical title-based matcher at `57cdb31`. Against that historical baseline, the hybrid has lower group-induced F1 (.718058 versus .738389) and higher B³ F1 (.828377 versus .806756).

- **Character TF-IDF.** The v1.1 development gain did not carry over for direct F1. Against .500, .475 added 14 TP and 76 FP, decreasing F1 by .003479. Against .800 it decreased direct F1 by .001802. Group-induced and B³ aggregate metrics were identical for .475 and .500. Both outscored .800 on those two grouping summaries.
- **Token Jaccard.** The improvement over the published cutoff carried over. Against .800, .450 added 725 TP and 329 FP, increasing direct F1 by .055252. Compared with .500, it added one TP and one FP, a gain of just .000033 direct F1. Group-induced F1 increased by .001640 and B³ F1 by .001612 versus .500.
- **Interpretation.** The broad Jaccard cutoff improvement holds on this split. The small v1.1 increment over v1 was negligible for Jaccard direct matching and reversed in sign for TF-IDF. The fixed results stand without a post-evaluation cutoff change.

## Audit and reproducibility

`provenance.json` pins all inputs, cutoffs, SHA-256 fingerprints, package versions, and commit IDs. Execution used Python 3.11.9, NumPy 2.2.4, SciPy 1.16.1 and scikit-learn 1.7.1 from the Task 2 venv, with notebook-free scripts and one BLAS/OpenMP thread. `execution.log` contains emitted results. The artifact directory is sealed with `SHA256SUMS` and read-only permissions. The tracked checkout, matcher source, Cora data, and prior experiment files were not edited. No new sweep or tuning ran.

Read `ERROR_ANALYSIS.md` for descriptive held-out errors and `UNCERTAINTY.md` for interval construction and limitations. `REPRODUCE.md` identifies the approved execution command and checksum procedure. This task stops at the completed evaluation.
