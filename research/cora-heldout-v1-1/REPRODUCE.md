# Verify and reproduce the sealed run

The execution command for the initial run was:

```bash
env -i PATH="$PATH" bash /home/zenoguy/Desktop/projects/VMARO/cache/cora-heldout-v1-1/run.sh
```

The runner uses the v1.1 detached worktree, the baseline Python 3.11.9 venv and the existing frozen inputs under `cache`. It checks the v1.1 config SHA-256, archived comparator hashes, exact commit IDs, source cleanliness, interpreter and package versions, both data files, split manifest and work/record disjointness before any score computation. It refuses to write into an already evaluated directory. Score conditions are in `FROZEN_COMPARISONS.md` and `provenance.json`. The plotting command used Matplotlib 3.11.2 from system Python and read the sealed-run tables plus prior archived metrics.

To verify the delivered run without recomputing scores:

```bash
cd /home/zenoguy/Desktop/projects/VMARO/cache/cora-heldout-v1-1
sha256sum --check SHA256SUMS
```

Any explicitly approved retry should use a fresh sibling copy containing only `run.sh`, `run_evaluation.py`, the frozen conditions and its checksum. Recompute that checksum file's path for the new location while retaining the same checksum value. Keep the sealed artifact directory as the reference for this run.
