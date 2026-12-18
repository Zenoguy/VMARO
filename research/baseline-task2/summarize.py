import ast
import csv
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
out = root/"outputs"
logs = root/"logs"
archive = root/"archive"
rows = []

def record(paper, result, values, source, status="VERIFIED BY FRESH EXECUTION"):
    rows.append(dict(paper=paper, result=result, status=status, source=source, **values))

def metrics(tp,fp,fn):
    return dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn) if tp+fn else None,f1=2*tp/(2*tp+fp+fn) if tp+fp+fn else None)

def compare(p,q):
    assert p.read_text() == q.read_text(), (p,q)

for name in ("new_matcher_acl_results.json","order_stability.json","madi_audit_pairwise_check.json"):
    compare(root/"validation/results"/name,archive/"paper/validation/results"/name)
for name in ("comparison_metrics.csv","comparison_curves.csv","comparison_errors.csv","comparison_manifest.json"):
    compare(out/"lexical"/name,archive/"paper/reproduction/results"/name)
for name in ("cap_summary.csv","cap_trials.csv","dedup_summary.csv","pair_predictions.csv","lexical_thresholds.csv","manifest.json"):
    compare(out/"historical-acl"/name,archive/"paper/reproduction/results"/name)
for name in ("cora_clusters","cora_lexical_clusters","cora_fuzzy","cora_affirmative","doi","madi_full","madi_clusters"):
    local = "crossref" if name=="doi" else name.replace("_","-")
    compare(logs/(local+".log"),archive/"investigator"/(name+".log"))
for path in sorted((out/"madi-pairs").glob("*.tsv")):
    compare(path,archive/"investigator"/path.name)

acl = json.loads((root/"validation/results/new_matcher_acl_results.json").read_text())
order = json.loads((root/"validation/results/order_stability.json").read_text())
for mode, data in acl["modes"].items():
    p=data["pairwise"]
    record("Table 1",mode,metrics(p["tp"],p["fp"],p["fn"]),"validation/results/new_matcher_acl_results.json")
    for cap, r in data["cap"].items():
        record("Fig. 2a",f"{mode}, cap {cap}",r,"validation/results/new_matcher_acl_results.json")
    record("Section 5.1",mode,dict(pair_patterns=order[mode]["distinct_pair_patterns"],
               matched_pair_counts=order[mode]["group_count_patterns"]),"validation/results/order_stability.json")

comparison=list(csv.DictReader((out/"lexical/comparison_metrics.csv").open()))
for item in comparison:
    if item["rule"]=="VMARO shipped":
        if item["dataset"]=="Cora":
            record("Historical Cora","57cdb31 normalized title replay",metrics(*(int(item[k]) for k in ("tp","fp","fn"))),"outputs/lexical/comparison_metrics.csv")
        continue
    if item["dataset"]=="ACL-arXiv" and item["threshold"] not in ("","0.8"):
        continue
    record("Table 1" if item["dataset"]=="ACL-arXiv" else "Tables 3–4",
           (item["rule"]+" "+item["threshold"]).strip(),
           metrics(*(int(item[k]) for k in ("tp","fp","fn"))),"outputs/lexical/comparison_metrics.csv")

cluster_lines=(logs/"cora-clusters.log").read_text().splitlines()
for i,line in enumerate(cluster_lines):
    match=re.match(r"INDEPENDENT (.+) TP/FP/FN (\d+) (\d+) (\d+) groups (\d+)",line)
    if match:
        name,tp,fp,fn,groups=match.groups()
        b3=float(cluster_lines[i+1].split("B3 P/R/F1 ")[1].split()[2])
        record("Table 2",name,dict(metrics(int(tp),int(fp),int(fn)),groups=int(groups),b3_f1=b3),"logs/cora-clusters.log")
for line in (logs/"cora-fuzzy.log").read_text().splitlines():
    if line.startswith(("dev records","held-out records")):
        split=line.split()[0]
    if line.startswith(("tuned title only","tuned evidence")):
        label,direct,grouped=re.match(r"(.+) direct (\(.+\)) grouped (\(.+\))",line).groups()
        for mode,value in (("direct",direct),("grouped",grouped)):
            record("Cora supplementary fuzzy",f"{split} {label} {mode}",metrics(*ast.literal_eval(value)[:3]),"logs/cora-fuzzy.log")
line=next(line for line in (logs/"cora-direct.log").read_text().splitlines() if line.startswith("parsed_first_author TP "))
record("Table 3","Revised VMARO direct pair probe",metrics(*(int(line.split()[i]) for i in (2,4,6))),"logs/cora-direct.log")

for line in (logs/"madi-clusters.log").read_text().splitlines():
    match=re.match(r"INDEPENDENT (.+) TP/FP/FN (\d+) (\d+) (\d+) groups (\d+)",line)
    if match:
        name,tp,fp,fn,groups=match.groups()
        record("Table 5",name,dict(metrics(int(tp),int(fp),int(fn)),groups=int(groups)),"logs/madi-clusters.log")
for line in (logs/"madi-full.log").read_text().splitlines():
    if line.startswith(("crossref records","open_alex records")):
        source=line.split()[0]
    if line.startswith("hard-veto direct TP"):
        record("Section 5.5",f"{source} hard veto direct",metrics(*(int(line.split()[i]) for i in (5,6,7))),"logs/madi-full.log")
audit=json.loads((root/"validation/results/madi_audit_pairwise_check.json").read_text())
record("Section 5.5","Frozen proposal adjudications",{"audit_assessments":audit["assessments"]},"validation/results/madi_audit_pairwise_check.json")

doi=(logs/"crossref.log").read_text().splitlines()
totals=ast.literal_eval(next(line for line in doi if line.startswith("isolated totals ")).removeprefix("isolated totals "))
record("Table 6","Selected positive DOI pairs",dict(totals, unambiguous_total=5),"logs/crossref.log")
record("Table 6","Competing deposits",dict(
    other_competing_cases=sum(line.startswith("authentic competing deposits ") and "groups 3 links []" in line for line in doi),
    nature_cases=sum(line.startswith("authentic Nature ") and "groups 3 links []" in line for line in doi)), "logs/crossref.log")
def final_links(line):
    return ast.literal_eval(line.rsplit(" links ",1)[1].split(" expected ",1)[0])

control=next(line for line in doi if line.startswith("real unrelated"))
record("Table 6","Unrelated distinct DOIs",dict(final_links=len(final_links(control))),"logs/crossref.log")
fixtures=[line for line in doi if line.startswith("fixture ")]
record("Table 6","Constructed controls",dict(reciprocal_links=sum(len(final_links(l)) for l in fixtures if "consistent reciprocal" in l),
       rejected_conflict_chain_invalid=sum(not final_links(l) for l in fixtures if "consistent reciprocal" not in l)), "logs/crossref.log")

def pairs(source,variant):
    return {tuple(sorted(line.split("\t"))) for line in (out/"madi-pairs"/f"{source}-{variant}-pairs.tsv").read_text().splitlines()}

with (root/"validation/data/madi_unlabelled_audit_142.csv").open() as stream:
    audit_rows=list(csv.DictReader(stream))
for source,prefix in (("crossref","C"),("open_alex","O")):
    annotated={tuple(sorted((r["left_id"],r["right_id"]))) for r in audit_rows if r["id"].startswith(prefix)}
    confirmed={tuple(sorted((r["left_id"],r["right_id"]))) for r in audit_rows if r["id"].startswith(prefix) and "publisher-confirmed" in r["assessment"]}
    added=pairs(source,"affirmative")-pairs(source,"current")
    removed=pairs(source,"affirmative")-pairs(source,"part")
    assert annotated <= added and removed == confirmed
    record("Section 5.5",f"{source} proposal identities",dict(audited_links=len(annotated),
           audit_links_found_in_new_predictions=len(annotated&added),confirmed_links_removed=len(removed)),
           "outputs/madi-pairs/ and validation/data/madi_unlabelled_audit_142.csv")
runtime=out/"runtime/runtime_summary.csv"
if runtime.exists():
    for item in csv.DictReader(runtime.open()):
        if item["records"]=="1295":
            record("Fig. 3",item["method"],dict(item),"outputs/runtime/runtime_summary.csv")
(root/"result-map.json").write_text(json.dumps(rows,indent=2)+"\n")
fields=list(dict.fromkeys(k for row in rows for k in row))
with (root/"result-map.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields)
    writer.writeheader()
    writer.writerows({k:json.dumps(v) if isinstance(v,(list,dict)) else v for k,v in row.items()} for row in rows)
print(f"{len(rows)} result rows")
