import collections
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parent
archive=root.parent/"baseline-task2/archive/investigator/crossref"
selection=json.loads((archive/"selected.json").read_text())
reserved={d for pair in selection["isolated"] for d in pair}
reserved.update(selection["multiple_targets"])
for name in ("preprint.json","publication.json","nature-other-preprint.json"):
    reserved.add(json.loads((archive/name).read_text())["message"]["DOI"].lower())
scan=json.loads((archive/"relation_scan.json").read_text())["message"]["items"]
targets=collections.defaultdict(list)
for item in scan:
    pre=item["DOI"].lower()
    for edge in item["relation"].get("is-preprint-of",[]):
        if edge.get("id-type")=="doi":
            targets[edge["id"].lower()].append((pre,item))
for pub,entries in targets.items():
    if pub in reserved:
        reserved.update(pre for pre,_ in entries)
def digest(pre,pub):
    return hashlib.sha256(f"vmaro-crossref-v1-121|{pre}|{pub}".encode()).hexdigest()
prefix=collections.defaultdict(list)
for pub,entries in targets.items():
    eligible=[(pre,item) for pre,item in entries if pre not in reserved and pub not in reserved and pre!=pub]
    if eligible:
        pre,item=min(eligible,key=lambda x:digest(x[0],pub))
        prefix[pre.split("/")[0]].append((pre,pub,item))
selected=[]
for key,rows in sorted(prefix.items(),key=lambda x:(-len(x[1]),x[0]))[:8]:
    for pre,pub,item in sorted(rows,key=lambda r:digest(r[0],r[1]))[:4]:
        selected.append(dict(candidate_id=f"A{len(selected)+1:02}", pre=pre,pub=pub,prefix=key,
                             selection_hash=digest(pre,pub),scan_record=item))
assert len(selected)==32 and len({r["pub"] for r in selected})==32
(root/"frame_selection.json").write_text(json.dumps(dict(
    prefix_counts={k:len(v) for k,v in sorted(prefix.items())},selected=selected,
    reserved=sorted(reserved), scan_sha256=hashlib.sha256((archive/"relation_scan.json").read_bytes()).hexdigest()),indent=2)+"\n")
for r in selected:
    print(r["candidate_id"],r["pre"],r["pub"],r["scan_record"]["title"][0][:120])
