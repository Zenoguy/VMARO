import csv
import hashlib
import importlib.metadata as metadata
import itertools
import json
import platform
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from cluster_checks import memberships, partition
from compare import char_cosine_scores, exact_title_matches, jaccard_scores
from scripts.cora_fuzzy_experiment import author_list, idf_model, normalize, publication, signals
from scripts.madi_fuzzy_grouping import (
    affirmative_score, augmented_groups, predicted_pairs, seed_groups, title_candidates,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
GRID = [n/100 for n in range(50,96,5)]

def measure(kind, method, threshold, pred, gold):
    tp, fp, fn = len(pred & gold), len(pred - gold), len(gold - pred)
    return dict(method=method, kind=kind, threshold=threshold, tp=tp, fp=fp, fn=fn,
                precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn), f1=2*tp/(2*tp+fp+fn))

def grouped_metrics(method, threshold, groups, gold, reference):
    row = measure("group_induced", method, threshold, predicted_pairs(groups), gold)
    predicted = memberships(groups)
    overlap = {i:len(set(group).intersection(reference[i])) for i,group in predicted.items()}
    precision = sum(overlap[i]/len(predicted[i]) for i in predicted)/len(predicted)
    recall = sum(overlap[i]/len(reference[i]) for i in predicted)/len(predicted)
    return dict(row, groups=len(groups), b3_precision=precision, b3_recall=recall,
                b3_f1=2*precision*recall/(precision+recall))

def selection_key(row):
    tp,fp,fn = (row[k] for k in ("tp","fp","fn"))
    return Fraction(2*tp,2*tp+fp+fn), Fraction(tp,tp+fp) if tp+fp else -1, row["threshold"]

def pair_set(left, right, mask):
    return set(zip(left[mask].tolist(),right[mask].tolist()))

def error_sample(pred, gold, records, scores):
    examples = {}
    for kind, errors in (("false_positive", pred-gold), ("false_negative", gold-pred)):
        examples[kind] = dict(count=len(errors), examples=[
            dict(ids=[records[a]["id"],records[b]["id"]],
                 reference_work_ids=[records[a]["work"],records[b]["work"]],
                 titles=[records[a]["title"],records[b]["title"]],
                 score=scores.get((a,b)))
            for a,b in sorted(errors)[:5]])
    return examples

def main():
    protocol = ROOT/"research/protocols/cora_threshold_selection_v1.md"
    protocol_sha = hashlib.sha256(protocol.read_bytes()).hexdigest()
    assert protocol_sha == (ROOT/"protocol.sha256").read_text().split()[0]
    verified = json.loads((OUT/"split_verification.json").read_text())
    data = json.loads((ROOT/"development-only.json").read_text())
    records = [dict(r, norm=normalize(r["title"]), doi="", authors=author_list(r["author"]),
                    publication=publication(r)) for r in data["records"]]
    ids = {r["id"]:j for j,r in enumerate(records)}
    assert len(ids) == len(records) == 783
    assert hashlib.sha256("".join(f"{i}\n" for i in sorted(ids)).encode("ascii")).hexdigest() == verified["development"]["sha256"]
    gold = {(ids[a],ids[b]) for a,b in data["gold"]}
    assert len(gold) == 11572
    reference = memberships(partition(range(len(records)), gold))
    assert len(set(reference.values())) == 56
    assert {pair for group in set(reference.values()) for pair in itertools.combinations(group,2)} == gold

    titles = [r["title"] for r in records]
    left,right = np.triu_indices(len(records),k=1)
    lexical = {"character_tfidf":char_cosine_scores(titles,left,right),
               "token_jaccard":jaccard_scores(titles,left,right)}
    vector = idf_model([r["norm"] for r in records])
    edges = {}
    archived_edges = {}
    for pair, cosine in title_candidates(records,vector):
        a,b = (records[i] for i in pair)
        author,pub,conflict = signals(a,b)
        if not conflict and (author or pub):
            edges[pair] = cosine+.10*author
        original = affirmative_score(a,b,cosine)
        if original is not None:
            archived_edges[pair] = original[0]
    assert archived_edges == {pair:score for pair,score in edges.items() if score >= .65-1e-12}

    seeds = seed_groups(records)
    rows = [
        measure("direct","exact_normalized_title",None,
                pair_set(left,right,exact_title_matches(titles,left,right)),gold),
        grouped_metrics("revised_production_seeds",None,seeds,gold,reference),
    ]
    selected = {}
    errors = {}
    for method,scores in lexical.items():
        candidates = [measure("direct",method,t,pair_set(left,right,scores>=t),gold) for t in GRID]
        rows.extend(candidates)
        best = max(candidates,key=selection_key)
        selected[method] = best
        accepted = pair_set(left,right,scores>=best["threshold"])
        score_map = {(a,b):float(s) for a,b,s in zip(left,right,scores)}
        errors[method] = {"direct":error_sample(accepted,gold,records,score_map)}

    method = "affirmative_hybrid"
    for threshold in GRID:
        accepted = {p:s for p,s in edges.items() if s>=threshold-1e-12}
        rows.append(measure("direct",method,threshold,accepted.keys(),gold))
        rows.append(grouped_metrics(method,threshold,augmented_groups(records,seeds,accepted),gold,reference))
    best = max((r for r in rows if r["method"]==method and r["kind"]=="direct"),key=selection_key)
    selected[method] = best
    accepted = {p:s for p,s in edges.items() if s>=best["threshold"]-1e-12}
    induced = predicted_pairs(augmented_groups(records,seeds,accepted))
    errors[method] = {"direct":error_sample(accepted.keys(),gold,records,edges),
                      "group_induced":error_sample(induced,gold,records,edges)}

    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (OUT/"development_threshold_metrics.csv").open("w",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"development_threshold_metrics.json").write_text(json.dumps(rows,indent=2)+"\n")
    (OUT/"development_errors.json").write_text(json.dumps(errors,indent=2)+"\n")

    commit = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    assert commit == "e26567fb9a9e478e98fa63e5b74e15b095802341"
    options = {
        "character_tfidf": dict(implementation="archival reproduction/compare.py:88–93", analyzer="char",
            title_normalization="NFKC, casefold, strip punctuation, collapse whitespace",ngram_range=[3,5],
            smooth_idf=True,use_idf=True,sublinear_tf=False, norm="l2",dtype="float64",cosine_rounding_digits=12,
            fit_partition="development",fit_order="ascending record ID"),
        "token_jaccard": dict(implementation="archival reproduction/compare.py:78–85",
            unicode_normalization="NFKC", casefold=True,token_regex=r"\w+",empty_union_score=0,fit_partition=None),
        "affirmative_hybrid":dict(implementation="scripts/cora_fuzzy_experiment.py and scripts/madi_fuzzy_grouping.py",
            title_normalization="casefold, strip punctuation, collapse whitespace", char_ngrams=[3,4,5],
            idf="1 + ln((n+1)/(df+1))",tf="raw count",norm="l2",fit_partition="development",
            fit_order="ascending record ID",candidate_cosine_floor=.55, author_bonus=.10,publication_bonus=0,
            requires_affirmative_author_or_publication=True,first_author_conflict_veto=True,
            comparison_tolerance=1e-12, doi_projection="blank",
            grouping="fixed production seed groups plus ranked all-cross-pairs augmentation"),
    }
    archive = ROOT.parent/"baseline-task2/archive/paper/reproduction"
    sources = {str(p.relative_to(archive)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (archive/"compare.py",archive/"evaluate.py")}
    config = dict(
        protocol="cora_threshold_selection_v1", protocol_sha256=protocol_sha,
        status="frozen_pending_explicit_holdout_approval",git_commit=commit,
        main_baseline_git_commit="2bb032e35efa72c766731d12e8ef20eac3f88b7c",
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        archival_source_sha256=sources, split=verified, seed=42,
        threshold_grid=GRID, primary_metric="direct development pairwise F1",
        tiebreakers=["higher precision","higher threshold"],
        python=platform.python_version(), packages={k:metadata.version(k) for k in ("numpy","scipy","scikit-learn")},
        methods=[dict(name=name,threshold=row["threshold"],preprocessing=options[name],development_metrics=row)
                 for name,row in selected.items()],
        held_out_execution=False,
    )
    target = OUT/"selected_threshold_configuration.json"
    with target.open("x") as stream:
        json.dump(config,stream,indent=2,allow_nan=False)
        stream.write("\n")
    print(json.dumps(selected,indent=2))

if __name__=="__main__":
    main()
