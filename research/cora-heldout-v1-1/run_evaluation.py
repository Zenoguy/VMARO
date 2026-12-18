import csv
import hashlib
import importlib.metadata as metadata
import itertools
import json
import platform
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from cluster_checks import memberships, partition
from compare import jaccard_scores
from evaluate import normalized_title
from scripts.cora_fuzzy_experiment import author_list, complete_link, idf_model, normalize, publication, signals, work_split
from scripts.madi_fuzzy_grouping import affirmative_score, augmented_groups, part_conflict, predicted_pairs, seed_groups, title_candidates

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parent
BASE = CACHE/"baseline-task2"
V1 = CACHE/"cora-threshold-v1"
V11 = CACHE/"cora-threshold-v1-1"
FROZEN = V11/"outputs/selected_threshold_configuration.json"
ORIGINAL = "57cdb319ffa411cbd8ad6b05f2a7d78e79655166"
BOOT_SEED = 20261218
REPLICATES = 4000

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(name,value):
    with (ROOT/name).open("x") as stream:
        stream.write(json.dumps(value,indent=2,allow_nan=False)+"\n")

def ids_hash(ids):
    return hashlib.sha256("".join(f"{i}\n" for i in sorted(ids)).encode("ascii")).hexdigest()

def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()

def preflight():
    assert sha(FROZEN)==(FROZEN.parent/"configuration.sha256").read_text().split()[0]
    assert sha(ROOT/"FROZEN_COMPARISONS.md")== (ROOT/"fixed-comparisons.sha256").read_text().split()[0]
    cfg=json.loads(FROZEN.read_text())
    cuts={m["name"]:m["threshold"] for m in cfg["methods"]}
    assert cuts=={"character_tfidf":.475,"token_jaccard":.450,"affirmative_hybrid":.650}
    assert cfg["held_out_execution"] is False
    assert sha(V11/"research/protocols/cora_threshold_selection_v1_1_amendment.md")==cfg["protocol_sha256"]
    assert sha(V11/"run_boundary.py")==cfg["runner_sha256"]
    v1path=V1/"outputs/selected_threshold_configuration.json"
    assert sha(v1path)==cfg["parent_configuration_sha256"]
    assert sha(v1path)==(v1path.parent/"configuration.sha256").read_text().split()[0]
    v1=json.loads(v1path.read_text())
    v1cuts={m["name"]:m["threshold"] for m in v1["methods"]}
    assert v1cuts=={"character_tfidf":.50,"token_jaccard":.50,"affirmative_hybrid":.65}
    assert git("rev-parse","HEAD")==cfg["git_commit"]
    main=git("-C",str(BASE.parent.parent),"rev-parse","refs/heads/main")
    assert main==cfg["main_baseline_git_commit"]
    assert not git("diff","HEAD","--","scripts","utils")
    assert platform.python_version()==cfg["python"]
    assert {p:metadata.version(p) for p in cfg["packages"]}==cfg["packages"]
    archive=BASE/"archive/paper/reproduction"
    for path,checksum in cfg["archival_source_sha256"].items():
        assert sha(archive/path)==checksum
    assert sha(V1/"development-only.json")==cfg["development_projection_sha256"]
    files={n:BASE/("cora-split.csv" if n=="cora-split.csv" else "inputs/cora/"+n)
           for n in ("cora.csv","cora_gt.csv","cora-split.csv")}
    assert {k:sha(p) for k,p in files.items()}==cfg["split"]["dataset_sha256"]
    with files["cora-split.csv"].open(newline="") as stream:
        manifest_rows=list(csv.DictReader(stream))
    manifest={int(r["record_id"]):r for r in manifest_rows}
    assert len(manifest_rows)==len(manifest)==1295
    assert all(r["seed"]=="42" and r["assignment"] in {"development","evaluation"} for r in manifest.values())
    dev={i for i,r in manifest.items() if r["assignment"]=="development"}
    held=manifest.keys()-dev
    with files["cora_gt.csv"].open(newline="") as stream:
        raw=[tuple(sorted(map(int,r))) for r in csv.reader(stream,delimiter="|")]
    gold=set(raw)
    assert len(raw)==len(gold)==17184 and all(a<b and a in manifest and b in manifest for a,b in gold)
    ref=memberships(partition(manifest,gold))
    assert all(row["reference_work_id"]==f"cora-{min(ref[i])}" for i,row in manifest.items())
    assert not dev&held and not {ref[i] for i in dev}&{ref[i] for i in held}
    assert [dev,held]==work_split(manifest,gold)
    hold_gold={(a,b) for a,b in gold if a in held and b in held}
    for label,ids in (("development",dev),("held_out",held)):
        expected=cfg["split"][label]
        assert dict(records=len(ids),works=len({ref[i] for i in ids}),
                    positive_pairs=sum(a in ids and b in ids for a,b in gold),sha256=ids_hash(ids))==expected
        assert expected["works"]==56
    frozen_dev=json.loads((V1/"development-only.json").read_text())["records"]
    assert {r["id"] for r in frozen_dev}==dev
    held_rows={}
    with files["cora.csv"].open(newline="") as stream:
        seen=set()
        for r in csv.DictReader(stream,delimiter="|"):
            i=int(r["Entity Id"])
            assert i not in seen
            seen.add(i)
            if i in held:
                held_rows[i]={k:r[k] for k in ("title","author","venue","year","pages")}
    assert seen==manifest.keys() and held_rows.keys()==held
    records=[dict(id=i,work=manifest[i]["reference_work_id"],**held_rows[i]) for i in sorted(held_rows)]
    index={r["id"]:n for n,r in enumerate(records)}
    held_pairs={(index[a],index[b]) for a,b in hold_gold}
    original=(BASE/"source/original/utils/multi_api_fetcher.py").read_bytes()
    assert hashlib.sha256(original).hexdigest()=="c9208aa7aa8f0d51d11278e724751b80fdff7fa4b790a0c47053e7fe22ccd273"
    assert subprocess.check_output(["git","show",f"{ORIGINAL}:utils/multi_api_fetcher.py"])==original
    conditions=[dict(id=f"{name}_{suffix}",method=name,threshold=t,origin=origin)
                for name in ("character_tfidf","token_jaccard")
                for suffix,t,origin in (("published",.80,"published cutoff"),("v1",v1cuts[name],"v1 selected"),
                                        ("v1_1",cuts[name],"v1.1 selected"))]
    conditions.extend([dict(id="affirmative_hybrid",method="affirmative_hybrid",threshold=cuts["affirmative_hybrid"],origin="frozen"),
                       dict(id="original_production",method="original_production",threshold=None,origin=ORIGINAL)])
    write_json("provenance.json",dict(
       config_sha256=sha(FROZEN),fixed_comparisons_sha256=sha(ROOT/"FROZEN_COMPARISONS.md"),
       runner_sha256=sha(Path(__file__)),dataset_and_split=cfg["split"],conditions=conditions,
       original_git_commit=ORIGINAL,revised_git_commit=cfg["git_commit"],main_git_commit=main,
       development_projection_sha256=cfg["development_projection_sha256"],python=platform.python_version(),
       packages={p:metadata.version(p) for p in (*cfg["packages"],"requests")},platform=platform.platform(),
       work_overlap=0,record_overlap=0,bootstrap_seed=BOOT_SEED,bootstrap_replicates=REPLICATES,
       exposure="Historical full-corpus exploratory exposure and prior results on this work-disjoint partition."))
    return records,frozen_dev,held_pairs,conditions,original

def evaluate(records,dev,gold,conditions,original):
    left,right=np.triu_indices(len(records),k=1)
    titles=[r["title"] for r in records]
    model=TfidfVectorizer(analyzer="char",ngram_range=(3,5),norm="l2",dtype=np.float64)
    model.fit([normalized_title(r["title"]) for r in sorted(dev,key=lambda r:r["id"])])
    vectors=model.transform([normalized_title(t) for t in titles])
    tfidf=(vectors@vectors.T).toarray().clip(0,1).round(12)[left,right]
    jaccard=jaccard_scores(titles,left,right)
    scores={"character_tfidf":tfidf,"token_jaccard":jaccard}
    papers=[dict(id=i,title=r["title"],norm=normalize(r["title"]),doi="",authors=author_list(r["author"]),
                  publication=publication(r)) for i,r in enumerate(records)]
    dev_vector=idf_model([normalize(r["title"]) for r in sorted(dev,key=lambda r:r["id"])])
    namespace={}
    exec(compile(original,"original_production_multi_api_fetcher.py","exec"),namespace)
    native=namespace["MultiAPIFetcher"]()._deduplicate
    matcher_input=[dict(id=i,title=r["title"],doi="") for i,r in enumerate(records)]
    indexed_groups=defaultdict(list)
    for r in matcher_input:
        key=" ".join(re.sub(r"[^\w\s]","",r["title"].lower()).split())
        indexed_groups[key].append(r["id"])
    assert {p["id"] for p in native(matcher_input)}=={g[0] for g in indexed_groups.values()}
    result={}
    for c in conditions:
        method,t=c["method"],c["threshold"]
        if method in scores:
            similarity=scores[method]
            keep=similarity>=t
            edges={(int(a),int(b)):float(s) for a,b,s in zip(left[keep],right[keep],similarity[keep])}
            induced=complete_link(edges)
            groups=partition(range(len(records)),induced)
            assert induced<=edges.keys()
            direct=set(edges)
        elif method=="affirmative_hybrid":
            assert t==.65
            edges={}
            for pair,cosine in title_candidates(papers,dev_vector):
                decision=affirmative_score(*(papers[i] for i in pair),cosine)
                if decision is not None:
                    edges[pair]=decision[0]
            direct=set(edges)
            groups=augmented_groups(papers,seed_groups(papers),edges)
        else:
            groups={tuple(g) for g in indexed_groups.values()}
            direct={(int(a),int(b)) for a,b in zip(left,right)
                    if len(native([matcher_input[a],matcher_input[b]]))==1}
            assert direct==predicted_pairs(groups)
        result[c["id"]]=(direct,groups)
    return result,papers,left,right,tfidf,jaccard

def pair_metrics(pred,gold):
    tp,fp,fn=len(pred&gold),len(pred-gold),len(gold-pred)
    return dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn),f1=2*tp/(2*tp+fp+fn))

def interval(values):
    valid=values[np.isfinite(values)]
    return dict(lower=float(np.quantile(valid,.025)),upper=float(np.quantile(valid,.975)),
                valid_replicates=len(valid)) if len(valid) else None

def bootstrap_pair(pred,truth,keys,weights,works):
    masks=(pred&truth,pred&~truth,~pred&truth)
    sums=weights@np.stack([np.bincount(keys[m],minlength=works**2) for m in masks],axis=1)
    tp,fp,fn=sums.T
    with np.errstate(divide="ignore",invalid="ignore"):
        return dict(precision=tp/(tp+fp),recall=tp/(tp+fn),f1=2*tp/(2*tp+fp+fn))

def errors_for(records,papers,pred,other,gold,scope,similarities):
    output={}
    for error,pairs in (("false_positive",pred-gold),("false_negative",gold-pred)):
        counts=Counter()
        examples={}
        for a,b in sorted(pairs):
            left,right=records[a],records[b]
            _,_,conflict=signals(papers[a],papers[b])
            t1,t2=(r["title"] for r in (left,right))
            cosine,jaccard=similarities[a,b]
            tags=[]
            if error=="false_positive" and (cosine>=.80 or jaccard>=.80):
                tags.append("high_title_similarity_across_gold_works")
            if conflict:
                tags.append("comparable_first_author_conflict")
            if part_conflict(t1,t2):
                tags.append("numbered_part_conflict")
            if re.search(r"\b(?:preprint|extended abstract|technical report|revised|version)\b",t1+" "+t2,re.I):
                tags.append("version_wording_requires_adjudication")
            if any(not p["authors"] or not p["publication"] for p in (papers[a],papers[b])):
                tags.append("missing_or_unusable_author_or_publication_evidence")
            if scope=="group_induced":
                if error=="false_positive" and (a,b) not in other:
                    tags.append("group_only_false_link")
                if error=="false_negative" and (a,b) in other:
                    tags.append("gold_direct_link_lost_in_grouping")
            if error=="false_negative" and cosine<.475 and jaccard<.450:
                tags.append("low_title_similarity_within_gold_work")
            if not tags:
                tags.append("other_unclassified")
            for tag in tags:
                counts[tag]+=1
                sample=examples.setdefault(tag,[])
                if len(sample)<2:
                    sample.append(dict(ids=[left["id"],right["id"]],works=[left["work"],right["work"]],
                                       titles=[t1,t2],authors=[left["author"],right["author"]],
                                       cosine=cosine,jaccard=jaccard))
        output[error]=dict(total=len(pairs),flag_counts=dict(counts),examples=examples)
    return output

def main():
    records,dev,gold,conditions,original=preflight()
    predicted,papers,left,right,tfidf,jaccard=evaluate(records,dev,gold,conditions,original)
    work_ids={w:i for i,w in enumerate(sorted({r["work"] for r in records}))}
    work=np.array([work_ids[r["work"]] for r in records])
    works=len(work_ids)
    truth=work[left]==work[right]
    assert {(int(a),int(b)) for a,b in zip(left[truth],right[truth])}==gold
    gold_groups=partition(range(len(records)),gold)
    reference=memberships(gold_groups)
    weights=np.random.default_rng(BOOT_SEED).multinomial(works,[1/works]*works,size=REPLICATES)
    pair_weights=weights[:,:,None]*weights[:,None,:]
    diagonal=np.arange(works)
    pair_weights[:,diagonal,diagonal]=weights
    pair_weights=pair_weights.reshape(REPLICATES,-1)
    keys=np.minimum(work[left],work[right])*works+np.maximum(work[left],work[right])
    similarity={(int(a),int(b)):(float(c),float(j)) for a,b,c,j in zip(left,right,tfidf,jaccard)}
    results=[]; intervals={}; series={}; error_details={}
    for c in conditions:
        label=c["id"]
        direct,groups=predicted[label]
        induced=predicted_pairs(groups)
        membership=memberships(groups)
        assert len(membership)==len(records)
        common=np.array([len(set(membership[i])&set(reference[i])) for i in range(len(records))])
        bp=common/np.array([len(membership[i]) for i in range(len(records))])
        br=common/np.array([len(reference[i]) for i in range(len(records))])
        p,r=float(bp.mean()),float(br.mean())
        denom=weights@np.bincount(work,minlength=works)
        bp_draw=(weights@np.bincount(work,weights=bp,minlength=works))/denom
        br_draw=(weights@np.bincount(work,weights=br,minlength=works))/denom
        boot_b3=dict(precision=bp_draw,recall=br_draw,f1=2*bp_draw*br_draw/(bp_draw+br_draw))
        group_metrics=pair_metrics(induced,gold)
        result=dict(c, candidate_pair_universe=len(left),direct=pair_metrics(direct,gold),
                    group_induced=dict(group_metrics,groups=len(groups),singletons=sum(len(g)==1 for g in groups),
                          incorrect_merge_pairs=group_metrics["fp"],missed_duplicate_pairs=group_metrics["fn"],
                          mixed_reference_groups=sum(len({work[i] for i in g})>1 for g in groups)),
                    b3=dict(precision=p,recall=r,f1=2*p*r/(p+r)))
        results.append(result)
        series[label]={}
        error_details[label]={}
        for scope,pred,other in (("direct",direct,induced),("group_induced",induced,direct)):
            mask=np.fromiter(((int(a),int(b)) in pred for a,b in zip(left,right)),bool,count=len(left))
            series[label][scope]=bootstrap_pair(mask,truth,keys,pair_weights,works)
            error_details[label][scope]=errors_for(records,papers,pred,other,gold,scope,similarity)
        series[label]["b3"]=boot_b3
        intervals[label]={scope:{metric:interval(values) for metric,values in boot.items()} for scope,boot in series[label].items()}
    contrasts=[]
    by_id={r["id"]:r for r in results}
    for name in ("character_tfidf","token_jaccard"):
        for suffix_a,suffix_b in (("v1","published"),("v1_1","published"),("v1_1","v1")):
            a,b=f"{name}_{suffix_a}",f"{name}_{suffix_b}"
            for scope in ("direct","group_induced","b3"):
                values=series[a][scope]["f1"]-series[b][scope]["f1"]
                contrasts.append(dict(method=name,selected=suffix_a,reference=suffix_b,scope=scope,
                    f1_difference=by_id[a][scope]["f1"]-by_id[b][scope]["f1"],interval=interval(values)))
    write_json("heldout_results.json",results)
    write_json("uncertainty.json",dict(replicates=REPLICATES,seed=BOOT_SEED,unit="reference work",
               percentiles=[2.5,97.5],intervals=intervals,paired_f1=contrasts))
    write_json("errors.json",dict(doi_status="All DOI values blank in Cora projection",conditions=error_details))
    for scope in ("direct","group_induced","b3"):
        rows=[dict(**c,**r[scope]) for c,r in zip(conditions,results)]
        with (ROOT/f"{scope}_comparison.csv").open("x",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    rows=[dict(**c,candidate_pair_universe=r["candidate_pair_universe"],
               **{f"{scope}_{k}":v for scope in ("direct","group_induced","b3") for k,v in r[scope].items()})
          for c,r in zip(conditions,results)]
    with (ROOT/"heldout_results.csv").open("x",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for r in results:
        print(r["id"],r["direct"],r["group_induced"],r["b3"])

if __name__=="__main__":
    main()
