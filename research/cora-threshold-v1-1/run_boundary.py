import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from compare import char_cosine_scores, jaccard_scores
from scripts.cora_fuzzy_experiment import author_list, complete_link, idf_model, normalize, publication, signals
from scripts.madi_fuzzy_grouping import affirmative_score, augmented_groups, predicted_pairs, seed_groups, title_candidates

ROOT = Path(__file__).resolve().parent
V1 = ROOT.parent/"cora-threshold-v1"
OUT = ROOT/"outputs"
sys.path.insert(0,str(V1))
from run_development import error_sample, grouped_metrics, measure, pair_set, selection_key

NEW = [i/1000 for i in range(200,501,25)]
PLATEAU = [.50,.55,.60,.65]
BOOTSTRAP_SEED = 20261218
BOOTSTRAP_REPLICATES = 4000

def write_json(name,data,mode="w"):
    with (OUT/name).open(mode) as stream:
        stream.write(json.dumps(data,indent=2,allow_nan=False)+"\n")

def number_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def error_examples(records, pairs, scores):
    return [dict(ids=[records[a]["id"],records[b]["id"]],
                 reference_work_ids=[records[a]["work"],records[b]["work"]],
                 titles=[records[a]["title"],records[b]["title"]],score=scores[a,b])
            for a,b in sorted(pairs)[:5]]

def boot_interval(a,b,left_work,right_work,truth,rng_weights):
    works = rng_weights.shape[1]
    keys = np.minimum(left_work,right_work)*works + np.maximum(left_work,right_work)
    classes = np.array([truth, truth&a, ~truth&a, truth&b, ~truth&b])
    counts = np.stack([np.bincount(keys[mask],minlength=works*works) for mask in classes],axis=1)
    weights = rng_weights[:,:,None]*rng_weights[:,None,:]
    diagonal = np.arange(works)
    weights[:,diagonal,diagonal] = rng_weights
    positives,atp,afp,btp,bfp = (weights.reshape(len(weights),-1)@counts).T
    delta = 2*atp/(positives+atp+afp)-2*btp/(positives+btp+bfp)
    return dict(lower=float(np.quantile(delta,.025)),upper=float(np.quantile(delta,.975)),
                median=float(np.median(delta)),replicates=len(delta),seed=BOOTSTRAP_SEED)

def main():
    commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    v1config=json.loads((V1/"outputs/selected_threshold_configuration.json").read_text())
    assert commit==v1config["git_commit"] and not v1config["held_out_execution"]
    data=json.loads((V1/"development-only.json").read_text())
    records=data["records"]
    ids={r["id"]:i for i,r in enumerate(records)}
    id_hash=hashlib.sha256("".join(f"{i}\n" for i in sorted(ids)).encode("ascii")).hexdigest()
    assert id_hash==v1config["split"]["development"]["sha256"]
    gold={(ids[a],ids[b]) for a,b in data["gold"]}
    work_index={w:i for i,w in enumerate(sorted({r["work"] for r in records}))}
    work=np.array([work_index[r["work"]] for r in records])
    ref_groups={w:tuple(np.flatnonzero(work==w).tolist()) for w in work_index.values()}
    reference={i:ref_groups[w] for i,w in enumerate(work)}
    assert len(ids)==len(records)==783 and len(gold)==11572 and len(ref_groups)==56
    left,right=np.triu_indices(len(records),k=1)
    truth=work[left]==work[right]
    assert pair_set(left,right,truth)==gold and len(left)==306153
    titles=[r["title"] for r in records]
    lexical={"character_tfidf":char_cosine_scores(titles,left,right),"token_jaccard":jaccard_scores(titles,left,right)}
    v1_rows=json.loads((V1/"outputs/development_threshold_metrics.json").read_text())
    weights=np.random.default_rng(BOOTSTRAP_SEED).multinomial(56,[1/56]*56,size=BOOTSTRAP_REPLICATES)
    metrics=[]; selected={}; intervals={}; distributions={}; errors={}
    for method,scores in lexical.items():
        assert scores.min()>=0 and scores.max()<=1
        previous={r["threshold"]:r for r in v1_rows if r["method"]==method and r["kind"]=="direct"}
        grid=NEW+sorted(t for t in previous if t>.50)
        direct_rows=[]
        for t in grid:
            mask=scores>=t
            pairs=pair_set(left,right,mask)
            fresh=measure("direct",method,t,pairs,gold)
            if t in previous:
                assert fresh==previous[t], (method,t)
            direct=previous[t] if t>.50 else fresh
            direct_rows.append(direct)
            edges={(a,b):float(s) for a,b,s in zip(left[mask],right[mask],scores[mask])}
            grouped=complete_link(edges)
            assert grouped<=pairs
            covered={i for p in grouped for i in p}
            from cluster_checks import partition
            groups=partition(range(len(records)),grouped)
            group=grouped_metrics(method,t,groups,gold,reference)
            metrics.extend([
                dict(direct,candidate_pairs=len(left), accepted_direct_pairs=len(pairs),
                     provenance="v1 retained and verified" if t>.50 else "v1.1 evaluated"),
                dict(group,candidate_pairs=len(left),accepted_direct_pairs=len(pairs),
                     singleton_count=len(records)-len(covered),provenance="v1.1 complete-link diagnostic"),
            ])
        best=max(direct_rows,key=selection_key)
        selected[method]=best
        pred=pair_set(left,right,scores>=best["threshold"])
        original=pair_set(left,right,scores>=.50)
        score_map={(a,b):float(s) for a,b,s in zip(left,right,scores)}
        changed=pred-original
        errors[method]=dict(selected=error_sample(pred,gold,records,score_map),
                           added_tp=len(changed&gold),added_fp=len(changed-gold),
                           gained_true_positives=error_examples(records,changed&gold,score_map),
                           additional_false_positives=error_examples(records,changed-gold,score_map))
        intervals[method]=boot_interval(scores>=.50,scores>=.55,work[left],work[right],truth,weights)
        intervals[method]["point_difference"]=previous[.50]["f1"]-previous[.55]["f1"]
        intervals[method]["added_tp_at_0_50"]=previous[.50]["tp"]-previous[.55]["tp"]
        intervals[method]["added_fp_at_0_50"]=previous[.50]["fp"]-previous[.55]["fp"]
        boundaries=[0]+grid+[1.0]
        distributions[method]={}
        for label,mask in (("gold_positive",truth),("other_pair",~truth)):
            values=scores[mask]
            counts,_=np.histogram(values,bins=boundaries)
            distributions[method][label]=dict(
                count=len(values),zero=int(np.count_nonzero(values==0)),one=int(np.count_nonzero(values==1)),
                quantiles=dict(zip(("p10","p25","median","p75","p90"),np.quantile(values,[.1,.25,.5,.75,.9]).tolist())),
                bins=[dict(lower=lo,upper=hi,count=int(n)) for lo,hi,n in zip(boundaries,boundaries[1:],counts)])

    papers=[dict(id=r["id"],title=r["title"],norm=normalize(r["title"]),doi="",
                 authors=author_list(r["author"]),publication=publication(r)) for r in records]
    vector=idf_model([r["norm"] for r in papers])
    candidates=list(title_candidates(papers,vector))
    eligible={}; gates={}; historical={}
    for pair,cosine in candidates:
        a,b=(papers[i] for i in pair)
        author,pub,conflict=signals(a,b)
        if (author or pub) and not conflict:
            eligible[pair]=cosine+.1*author
            gates[pair]="author_supported" if author else "publication_only"
        existing=affirmative_score(a,b,cosine)
        if existing is not None:
            historical[pair]=existing[0]
    baseline={p:s for p,s in eligible.items() if s>=.65-1e-12}
    assert baseline==historical
    seeds=seed_groups(papers)
    baseline_groups=augmented_groups(papers,seeds,baseline)
    hybrid=[]
    for threshold in PLATEAU:
        edges={p:s for p,s in eligible.items() if s>=threshold-1e-12}
        groups=augmented_groups(papers,seeds,edges)
        direct=measure("direct","affirmative_hybrid",threshold,edges.keys(),gold)
        group=grouped_metrics("affirmative_hybrid",threshold,groups,gold,reference)
        prior=next(r for r in v1_rows if r["method"]=="affirmative_hybrid" and r["kind"]=="direct" and r["threshold"]==threshold)
        assert prior==direct
        hybrid.append(dict(threshold=threshold,direct=direct,group_induced=group,
                           singleton_count=sum(len(g)==1 for g in groups),candidate_pairs=len(candidates),
                           edge_symmetric_difference_vs_065=len(edges.keys()^baseline.keys()),
                           group_symmetric_difference_vs_065=len(groups^baseline_groups),
                           induced_pair_symmetric_difference_vs_065=len(predicted_pairs(groups)^predicted_pairs(baseline_groups))))
    gate_stats={label:dict(count=len(vals),min_score=min(vals,default=None),max_score=max(vals,default=None),
                           below_065=int(sum(s<.65-1e-12 for s in vals)))
                for label in ("author_supported","publication_only")
                for vals in [[s for pair,s in eligible.items() if gates[pair]==label]]}
    v1_config_path=V1/"outputs/selected_threshold_configuration.json"
    successor=dict(v1config,protocol="cora_threshold_selection_v1_1_amendment",
                   protocol_sha256=number_hash(ROOT/"research/protocols/cora_threshold_selection_v1_1_amendment.md"),
                   parent_configuration_sha256=number_hash(v1_config_path),
                   runner_sha256=number_hash(Path(__file__)),
                   development_projection_sha256=number_hash(V1/"development-only.json"),
                   threshold_grid=dict(lexical=NEW+sorted(t for t in previous if t>.50),hybrid_plateau_checked=PLATEAU))
    successor["methods"]=[
        dict(m,threshold=selected[m["name"]]["threshold"],development_metrics=selected[m["name"]])
        if m["name"] in selected else m for m in v1config["methods"]]
    write_json("expanded_threshold_metrics.json",metrics)
    with (OUT/"expanded_threshold_metrics.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in metrics for k in r)))
        writer.writeheader()
        writer.writerows(metrics)
    write_json("score_distributions.json",dict(bin_rule="lower inclusive, upper exclusive except final inclusive bin",
               lexical=distributions))
    write_json("paired_work_bootstrap.json",intervals)
    write_json("hybrid_plateau.json",dict(raw_cosine_floor=.55,raw_candidates=len(candidates),
               eligible_pairs=len(eligible),gate_stats=gate_stats,thresholds=hybrid))
    write_json("development_errors.json",errors)
    write_json("selected_threshold_configuration.json",successor,mode="x")
    print(json.dumps(selected,indent=2))

if __name__=="__main__":
    main()
