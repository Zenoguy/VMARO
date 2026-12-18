import csv
import hashlib
import json
from pathlib import Path

from cluster_checks import memberships, partition
from scripts.cora_fuzzy_experiment import work_split

root = Path(__file__).resolve().parent
baseline = root.parent / "baseline-task2"
cora = baseline / "inputs/cora"
split = baseline / "cora-split.csv"
expected = {
    cora / "cora.csv": "587c8ce5a1d4c2b4c6db1185f5eed7cda89ce0750edf217f2345c9ac6fb056a1",
    cora / "cora_gt.csv": "a51bfcd6c2a7cc829177bc38e466516e195def5996c50b81b83b3e0080bbc453",
    split: "ed6ee497ee5bf7007493c6b10cd88b4daf320be0bf344d00dea3ed3e53e63fb1",
}
for path, sha in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, path
with split.open(newline="") as stream:
    manifest = {int(r["record_id"]): r for r in csv.DictReader(stream)}
assert all(r["seed"] == "42" and r["assignment"] in {"development", "evaluation"} for r in manifest.values())
dev = {i for i, r in manifest.items() if r["assignment"] == "development"}
held = manifest.keys() - dev
with (cora / "cora_gt.csv").open(newline="") as stream:
    pairs = [tuple(sorted(map(int, r))) for r in csv.reader(stream, delimiter="|")]
gold = set(pairs)
assert len(gold) == len(pairs) == 17184 and all(a < b for a, b in gold)
works = memberships(partition(manifest, gold))
assert all(r["reference_work_id"] == f"cora-{min(works[i])}" for i,r in manifest.items())
assert [dev, held] == work_split(manifest, gold)
assert not (dev & held) and not ({works[i] for i in dev} & {works[i] for i in held})
dev_gold = sorted((a, b) for a, b in gold if a in dev and b in dev)
held_gold = sum(a in held and b in held for a,b in gold)
assert (len(dev),len(held),len(dev_gold),held_gold) == (783,512,11572,5612)
with (cora / "cora.csv").open(newline="") as stream:
    ids = set()
    development = {}
    for row in csv.DictReader(stream, delimiter="|"):
        i = int(row["Entity Id"])
        assert i not in ids
        ids.add(i)
        if i in dev:
            development[i] = {key:row[key] for key in ("title","author","venue","year","pages")}
assert ids == manifest.keys() and development.keys() == dev
def partition_info(subset, pairs):
    return dict(records=len(subset), works=len({works[i] for i in subset}), positive_pairs=pairs,
                sha256=hashlib.sha256("".join(f"{i}\n" for i in sorted(subset)).encode("ascii")).hexdigest())
integrity = dict(
    dataset_sha256={p.name:h for p,h in expected.items()},
    development=partition_info(dev,len(dev_gold)),
    held_out=partition_info(held,held_gold),
    work_overlap=0, record_overlap=0, seed=42,
    partition_hash_serialization="sorted ASCII record IDs, one per line, including trailing newline",
)
assert integrity["development"]["works"] == integrity["held_out"]["works"] == 56
(root/"outputs/split_verification.json").write_text(json.dumps(integrity,indent=2)+"\n")
(root/"development-only.json").write_text(json.dumps(dict(
    records=[dict(id=i, work=manifest[i]["reference_work_id"], **development[i]) for i in sorted(dev)],
    gold=dev_gold),indent=2)+"\n")
