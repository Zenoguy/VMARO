# VMARO paper 121 baseline workspace

This ignored directory contains the Python 3.11.9 environment, frozen inputs, an isolated Git object store and pinned source export, archived evidence, and fresh execution results. The baseline uses the manuscript's archived inputs, thresholds, and protocols.

| Location | Contents |
|---|---|
| `archive/` | Recovered manuscript and investigator evidence. Existing historical outputs live here. |
| `inputs/` | Verified Cora and ACL/arXiv files and all five pinned MaDI inputs. Crossref captures stay with the archived fixture script. |
| `source/` | Git bundle and bare object store of the revised history, revised source export, and archived original matcher. |
| `logs/`, `outputs/`, `validation/results/` | Fresh stdout/stderr, scientific artifacts, and validators' JSON. |
| `datasets.json`, `cora-split.csv`, `git-commits.txt`, `source-checksums.txt` | Provenance and integrity records. |
| `environment.json`, `requirements.lock`, `environment.freeze.txt` | Interpreter, dependency versions and installed package provenance. |
| `REPORT.md`, `DISCREPANCIES.md`, `result-map.csv`, `result-map.json` | Report and paper-to-execution map. |

## Execute

Run from this directory. The scripts write fresh outputs to this workspace's result locations. Preserve outputs from this run before repeating if both runs must be retained.

```bash
env -i PATH="$PATH" bash run-baseline.sh
env -i PATH="$PATH" bash run-madi.sh
env -i PATH="$PATH" bash run-lexical.sh
venv/bin/python summarize.py
```

Run timing after the other scripts finish to reduce competition for CPU. The original run used the existing detached revised checkout. The commands above use its exported source and isolated Git object store. The historical replay was repeated through that copy and matched the initial execution. If reconstructing the local venv, use Python 3.11.9 and install `requirements.lock` into a fresh dedicated environment. The installed scientific versions are NumPy 2.2.4, SciPy 1.16.1, and scikit-learn 1.7.1. The final dependency check passed.

The temporary MaDI supplementary launcher redirects exactly one hard-coded TSV output-directory prefix to `outputs/madi-pairs/`. Its archived source, scoring logic and thresholds are preserved. The manuscript ZIP supplies the portable ACL and audit validators. `summarize.py` checks deterministic outputs against the archived artifacts with newline normalization and builds the CSV and JSON result maps from fresh output. Wall-clock measurements are compared separately.

MaDI raw provenance is the Scientific Papers base task at Git revision `062058d09c8abd97026e6d4e9908b433753f58d3`. All five input Git blob SHA-1 values matched before the benchmark ran. `check_madi.py` also records SHA-256s, ID uniqueness, label counts, and endpoint integrity. The raw inputs are kept in the ignored workspace.
