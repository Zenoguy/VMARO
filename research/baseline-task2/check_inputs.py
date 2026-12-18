import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from scripts.cora_fuzzy_experiment import read_cora, work_split

root = Path(__file__).resolve().parent
inputs = root / "inputs"
crossref = root / "archive/investigator/crossref"
expected = {
    "cora/cora.csv": ("587c8ce5a1d4c2b4c6db1185f5eed7cda89ce0750edf217f2345c9ac6fb056a1", "e33eb56a7b95b53f45682f589e497017ff7f12bf"),
    "cora/cora_gt.csv": ("a51bfcd6c2a7cc829177bc38e466516e195def5996c50b81b83b3e0080bbc453", "d807816192764cf72316f35aa386291a9eeacb5d"),
    "acl_arxiv.csv": ("01debb276bd571ccb3f74cc4bac949bff8f3233051f1d55b2e6f88c91f845f21", None),
}
manifest = {}
for name, (sha256, blob) in expected.items():
    data = (inputs / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha256
    assert blob is None or hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == blob
    manifest[name] = dict(bytes=len(data), sha256=sha256, git_blob_sha1=blob)

rows, gold = read_cora(inputs / "cora")
dev, evaluation = work_split(rows, gold)
assert not dev & evaluation and dev | evaluation == rows.keys()
groups = {i: {i} for i in rows}
for a, b in sorted(gold):
    group = groups[a] | groups[b]
    groups.update(dict.fromkeys(group, group))
assert not any(a in dev and b in evaluation or a in evaluation and b in dev for a,b in gold)
with (root / "cora-split.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["record_id", "reference_work_id", "assignment", "seed"])
    writer.writerows((i, f"cora-{min(groups[i])}", "development" if i in dev else "evaluation", 42) for i in sorted(rows))
manifest["cora_split"] = dict(seed=42, work_id_rule="minimum entity ID within the gold connected component",
    partitions={name: dict(records=len(side), works=len({min(groups[i]) for i in side}),
                           positives=sum(a in side and b in side for a,b in gold))
                for name,side in (("development",dev),("evaluation",evaluation))})
with (inputs/"acl_arxiv.csv").open() as f:
    acl=list(csv.DictReader(f))
manifest["acl_inclusion"] = dict(records=len(acl), works=len({r["work_id"] for r in acl}),
    sources=Counter(r["source"] for r in acl), source_notes=Counter(r["source_note"] for r in acl),
    positive_works=sum(n == 2 for n in Counter(r["work_id"] for r in acl).values()))
manifest["crossref"] = dict(
    hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(crossref.iterdir())},
    selection=json.loads((crossref/"selected.json").read_text()),
    timestamps={p.name:p.read_text().strip() for p in sorted(crossref.glob("*utc.txt"))},
    explicit_anchor_pair=["10.1101/2020.05.21.109546","10.1038/s41467-020-17892-0"],
    nature_overlap="One of the six selected positives and the Nature three-record competing-deposit case share the same publication."
)
manifest["madi"] = dict(revision="062058d09c8abd97026e6d4e9908b433753f58d3", status="blocked, raw host DNS failure",
    expected_git_blobs={
      "data/dblp.jsonl":"d7ab77285a1c4bef7fa5bf1033795c77d8b45165",
      "data/crossref.jsonl":"cb30018ecd1614e60e86127e1589c3ca16fedf33",
      "data/open_alex.jsonl":"d61e1cc51a426d172c17e07f77bb123df1fd855f",
      "entitymatching/dblp_crossref_test.csv":"c1527e35f1484ef4dcf2a9bee2fcf60dc9c50c97",
      "entitymatching/dblp_openalex_test.csv":"4ad2e44f9005ac871513652757798e25d746db95"})
archive = Path("/home/zenoguy/.codex/visualizations/2026/11/17/01a1e943-7554-79d1-9506-e7f7b9dccd4c/vmaro-independent-replay-evidence.zip")
archive_sha = hashlib.sha256(archive.read_bytes()).hexdigest()
assert archive_sha == "2606d1ca022b4c7202b43021ee7ee5219100b31cfe2214c6eb9431b18882a671"
manifest["investigator_zip"] = dict(path=str(archive), sha256=archive_sha)
for key, path in (("crossref_ablation_script",root/"archive/investigator/doi_ablation.py"),("madi_frozen_audit",root/"validation/data/madi_unlabelled_audit_142.csv")):
    manifest[key] = hashlib.sha256(path.read_bytes()).hexdigest()
(root/"datasets.json").write_text(json.dumps(manifest,indent=2)+"\n")
