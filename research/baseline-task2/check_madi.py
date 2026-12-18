import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
path = root / "datasets.json"
manifest = json.loads(path.read_text())
madi = manifest["madi"]
inputs = root / "inputs/madi"
ids = {}
files = {}
for upstream, expected in madi["expected_git_blobs"].items():
    name = Path(upstream).name
    p = inputs / name
    data = p.read_bytes()
    actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    assert actual == expected, (name,actual,expected)
    files[name] = dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),git_blob_sha1=actual)
    if name.endswith(".jsonl"):
        counts = Counter(json.loads(line)["id"] for line in data.splitlines())
        assert counts and set(counts.values()) == {1}, name
        ids[p.stem] = set(counts)
        files[name]["records"] = len(counts)

for pair_name, source in (("crossref","crossref"),("openalex","open_alex")):
    name = f"dblp_{pair_name}_test.csv"
    with (inputs/name).open(newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        pairs = [(a,b,int(label)) for a,b,label in reader]
    assert all(a in ids["dblp"] and b in ids[source] for a,b,label in pairs)
    assert len(pairs) == len({(a,b) for a,b,label in pairs}) == 6666
    counts = Counter(label for a,b,label in pairs)
    assert counts == {0:5000,1:1666}
    assert not ids["dblp"] & ids[source]
    files[name].update(header=header, rows=len(pairs), label_counts=counts, missing_endpoints=0, duplicate_pairs=0)
madi.update(status="verified pinned bytes, labels and endpoints",files=files)
path.write_text(json.dumps(manifest,indent=2)+"\n")
