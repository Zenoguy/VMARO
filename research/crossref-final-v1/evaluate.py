"""Run the frozen paired Crossref mechanism replay without live retrieval."""
import collections
import copy
import csv
import hashlib
import itertools
import json
import pathlib
import platform
import random
import statistics
import sys

import requests
from pinned_matcher import MultiAPIFetcher

D = pathlib.Path(__file__).resolve().parent
N = 4000
SEED = 20261218

def read_json(name):
    return json.loads((D/name).read_text())

def write_json(name,value):
    (D/name).write_text(json.dumps(value,indent=2,ensure_ascii=False,sort_keys=True)+"\n")

def write_csv(name,rows):
    with (D/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def pair(a,b):
    return tuple(sorted((a,b)))

def edges(records):
    found=set()
    for r in records:
        if r["source"]!="CrossRef":
            continue
        for kind in ("is-preprint-of","has-preprint"):
            for item in (r.get("crossref_relation") or {}).get(kind,[]):
                if item.get("id-type")=="doi":
                    target=MultiAPIFetcher._normalize_doi(item.get("id"))
                    if target:
                        found.add((r["doi"],target) if kind=="is-preprint-of" else (target,r["doi"]))
    return found

def score(rows,condition):
    tp=sum(r["positive"] and r[condition] for r in rows)
    fn=sum(r["positive"] and not r[condition] for r in rows)
    fp=sum(not r["positive"] and r[condition] for r in rows)
    tn=sum(not r["positive"] and not r[condition] for r in rows)
    def divide(a,b):
        return a/b if b else None
    return dict(pairs=len(rows),positives=tp+fn,negatives=fp+tn,tp=tp,fp=fp,fn=fn,tn=tn,
                precision=divide(tp,tp+fp),recall=divide(tp,tp+fn),f1=divide(2*tp,2*tp+fp+fn),
                false_merge_rate=divide(fp,fp+tn),false_merges=fp)

def quantile(values,q):
    values=sorted(values)
    i=(len(values)-1)*q
    lo=int(i)
    hi=min(lo+1,len(values)-1)
    return values[lo]+(values[hi]-values[lo])*(i-lo)

def bootstrap(rows):
    blocks=collections.defaultdict(list)
    for r in rows:
        blocks[r["dependency_block"]].append(r)
    keys=sorted(blocks)
    rng=random.Random(SEED)
    names=("precision","recall","f1","false_merge_rate","tp","fp","fn")
    values={k:{"A":[],"B":[],"A_minus_B":[]} for k in names}
    for _ in range(N):
        draw=[r for key in rng.choices(keys,k=len(keys)) for r in blocks[key]]
        a,b=score(draw,"A"),score(draw,"B")
        for k in names:
            if a[k] is not None:
                values[k]["A"].append(a[k])
            if b[k] is not None:
                values[k]["B"].append(b[k])
            if a[k] is not None and b[k] is not None:
                values[k]["A_minus_B"].append(a[k]-b[k])
    def summary(v):
        return {"defined_draws":len(v),"interval_95_percentile":[quantile(v,.025),quantile(v,.975)] if v else None}
    return {"blocks":len(keys),"draws":N,"seed":SEED,
            "statistics":{k:{c:summary(v) for c,v in group.items()} for k,group in values.items()}}

def main():
    assert not (D/"results.json").exists(), "Results already exist"
    for line in (D/"FREEZE.sha256").read_text().splitlines():
        expected,file=line.split("  ",1)
        assert hashlib.sha256((D/file).read_bytes()).hexdigest()==expected,file
    original,masked=read_json("original_inputs.json"),read_json("masked_inputs.json")
    assert original.keys()==masked.keys()
    for case,rows in original.items():
        assert masked[case]==[{k:v for k,v in r.items() if k!="crossref_relation"} for r in rows]
    with (D/"scored_pairs.csv").open(newline="",encoding="utf-8") as f:
        pairs=list(csv.DictReader(f))
    bycase=collections.defaultdict(list)
    for row in pairs:
        bycase[row["case_id"]].append(row)
    matcher=MultiAPIFetcher.__new__(MultiAPIFetcher)
    diagnostics=[]
    predictions={}
    group_rows=[]
    relations=[]
    for case,rows in original.items():
        record_ids={r["doi"] for r in rows}
        assert len(record_ids)==len(rows)
        raw_a=edges(rows)
        claimants=collections.defaultdict(set)
        incident=collections.defaultdict(set)
        for a,b in raw_a:
            claimants[b].add(a)
            incident[a].add((a,b)); incident[b].add((a,b))
        multi=sorted(b for b,claim in claimants.items() if len(claim)>1 and b in record_ids)
        for condition,inputs in [("A",rows),("B",masked[case])]:
            raw=edges(inputs)
            assert (condition!="B" or not raw)
            allowed=matcher._preprint_links(copy.deepcopy(inputs))
            groups=matcher._deduplicate(copy.deepcopy(inputs))
            member_sets=[sorted([g["doi"],*(p["doi"] for p in g.get("duplicate_records",[]))]) for g in groups]
            all_members=[d for group in member_sets for d in group]
            assert len(all_members)==len(record_ids) and set(all_members)==record_ids
            actual={pair(a,b) for group in member_sets for a,b in itertools.combinations(group,2)}
            # The pinned historical replay checked invariance to input reversal.
            reverse=matcher._deduplicate(copy.deepcopy(inputs[::-1]))
            reverse_pairs={pair(a,b) for g in reverse for a,b in itertools.combinations(
                [g["doi"],*(p["doi"] for p in g.get("duplicate_records",[]))],2)}
            assert actual==reverse_pairs,case
            for i,group in enumerate(member_sets,1):
                for doi in group:
                    group_rows.append(dict(case_id=case,condition=condition,group_id=f"{case}/{i}",doi=doi,group_size=len(group)))
            predictions[(case,condition)]=actual
            universe={pair(r["preprint_doi"],r["publication_doi"]) for r in bycase[case]}
            for a,b in sorted(raw):
                relations.append(dict(case_id=case,condition=condition,preprint_doi=a,publication_doi=b,
                                      both_fetched=a in record_ids and b in record_ids,allowed=allowed.get(a)==b,
                                      final_merge=pair(a,b) in actual))
            positive_pairs={pair(r["preprint_doi"],r["publication_doi"]) for r in bycase[case] if r["original_decision"]=="Confirmed same work"}
            abstain=bool(multi) and not any(any(target in p for target in multi) for p in actual)
            diagnostics.append(dict(case_id=case,condition=condition,records=len(rows),groups=len(groups),
                                    baseline_multi_claimant=bool(multi),multi_claimant_targets=" | ".join(multi),
                                    raw_relation_edges=len(raw),accepted_relation_edges=len(allowed),
                                    accepted_edges_fetched=sum(a in record_ids and b in record_ids for a,b in allowed.items()),
                                    edges_to_unfetched=sum(a not in record_ids or b not in record_ids for a,b in raw),
                                    predicted_pairs=len(actual),any_merge=bool(actual),
                                    labelled_positive_merges=len(actual&positive_pairs),
                                    multi_claimant_abstention=abstain,
                                    active_multi_claimant_abstention=abstain and condition=="A",
                                    unlabelled_predicted_pairs=len(actual-universe),
                                    unlabelled_pair_ids=" | ".join(" + ".join(p) for p in sorted(actual-universe))))
    for row in pairs:
        a,b=row["preprint_doi"],row["publication_doi"]
        case=row["case_id"]
        target=pair(a,b)
        raw=edges(original[case])
        involved=[(x,y) for x,y in raw if a in (x,y) or b in (x,y)]
        candidates=matcher._preprint_links(copy.deepcopy(original[case]))
        row.update(positive=row["original_decision"]=="Confirmed same work",
                   A=target in predictions[(case,"A")],B=target in predictions[(case,"B")],
                   observed_direct_edge=(a,b) in raw or (b,a) in raw,
                   observed_relation_stratum="direct Crossref edge" if (a,b) in raw or (b,a) in raw else
                   ("mixed registry" if row["registry_stratum"]=="mixed registry" else "no direct Crossref edge"),
                   allowed_in_A=candidates.get(a)==b or candidates.get(b)==a,
                   incident_edge_count=len(involved),
                   baseline_conflicting_incident_edge=any(sum(d in e for e in raw)>1 for d in (a,b)),
                   incomplete_metadata=any(not r["authors"] or not r["title"] for r in original[case] if r["doi"] in (a,b)))
        row["error_A"]="FN" if row["positive"] and not row["A"] else "FP" if not row["positive"] and row["A"] else ""
        row["error_B"]="FN" if row["positive"] and not row["B"] else "FP" if not row["positive"] and row["B"] else ""
        row["mechanism_note"]=("merged by isolated preprint relation" if row["A"] else
            "distinct DOI without accepted relation; conflicting incident claims" if row["baseline_conflicting_incident_edge"] else
            "distinct DOI without accepted relation; direct claim rejected" if row["observed_direct_edge"] else
            "distinct DOI without direct Crossref relation")
    scopes={
        "primary_version_pairs_and_ordinary_negatives":[r for r in pairs if r["category"] in ("version_positive","ordinary_negative")],
        "all_eligible_comparisons":[*pairs],
        "supervisor_and_round2_only":[r for r in pairs if r["authority"]!="Round 1 independent evidence (first pass)" and r["category"] in ("version_positive","ordinary_negative")],
        "round1_first_pass_only":[r for r in pairs if r["authority"]=="Round 1 independent evidence (first pass)"],
        "round1_supervisor_only":[r for r in pairs if r["authority"]=="Round 1 supervisor" and r["category"] in ("version_positive","ordinary_negative")],
        "round2_single_reviewer_only":[r for r in pairs if r["authority"]=="Round 2 single reviewer" and r["category"] in ("version_positive","ordinary_negative")],
    }
    for field in ("category","observed_relation_stratum","registry_stratum","incomplete_metadata","baseline_conflicting_incident_edge"):
        for value in sorted({r[field] for r in pairs},key=str):
            scopes[f"{field}:{value}"]=[r for r in pairs if r[field]==value]
    metrics=[]
    for name,rows in scopes.items():
        for condition in ("A","B"):
            metrics.append(dict(scope=name,condition=condition,dependency_blocks=len({r["dependency_block"] for r in rows}),**score(rows,condition)))
    uncertainty={name:bootstrap(scopes[name]) for name in ("primary_version_pairs_and_ordinary_negatives","all_eligible_comparisons","supervisor_and_round2_only")}
    summary=[]
    for condition in ("A","B"):
        c=[r for r in diagnostics if r["condition"]==condition]
        summary.append(dict(condition=condition,cases=len(c),any_merge_cases=sum(r["any_merge"] for r in c),
                            any_merge_fraction=sum(r["any_merge"] for r in c)/len(c),
                            baseline_multi_claimant_cases=sum(r["baseline_multi_claimant"] for r in c),
                            multi_claimant_abstentions=sum(r["multi_claimant_abstention"] for r in c),
                            active_multi_claimant_abstentions=sum(r["active_multi_claimant_abstention"] for r in c),
                            unlabelled_predicted_pairs=sum(r["unlabelled_predicted_pairs"] for r in c),
                            raw_relation_edges=sum(r["raw_relation_edges"] for r in c),
                            accepted_relation_edges=sum(r["accepted_relation_edges"] for r in c),
                            accepted_edges_fetched=sum(r["accepted_edges_fetched"] for r in c),
                            edges_to_unfetched=sum(r["edges_to_unfetched"] for r in c)))
    write_csv("pair_predictions.csv",pairs)
    write_csv("group_assignments.csv",group_rows)
    write_csv("case_diagnostics.csv",diagnostics)
    write_csv("relation_diagnostics.csv",relations)
    write_csv("metrics.csv",metrics)
    write_json("paired_block_uncertainty.json",uncertainty)
    write_json("results.json",{"metrics":metrics,"case_summary":summary,"environment":{"python":platform.python_version(),"requests":requests.__version__,"platform":platform.platform()},
                               "unresolved_pairs_excluded":3,"uncertainty_file":"paired_block_uncertainty.json",
                               "reversed_order_invariance":True})
    print(json.dumps({"metrics":metrics[:12],"case_summary":summary},indent=2))

if __name__=="__main__":
    main()
