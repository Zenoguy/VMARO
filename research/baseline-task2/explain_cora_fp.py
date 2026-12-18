import json
from pathlib import Path
from scripts.cora_fuzzy_experiment import author_list, idf_model, normalize, publication, read_cora, work_split
from scripts.madi_fuzzy_grouping import affirmative_score, augmented_groups, predicted_pairs, seed_groups, title_candidates

root = Path(__file__).resolve().parent
rows, gold = read_cora(root/"inputs/cora")
dev, held = work_split(rows,gold)
vector = idf_model([normalize(rows[i]["title"]) for i in sorted(dev)])
predictions = {}
for split, ids in (("full",rows),("dev",dev),("held",held)):
    indexed = sorted(ids)
    records = [dict(id=i, title=rows[i]["title"], norm=normalize(rows[i]["title"]), doi="",
                    authors=author_list(rows[i]["author"]), publication=publication(rows[i])) for i in indexed]
    seed = seed_groups(records)
    edges = {}
    for (a,b),cosine in title_candidates(records,vector):
        scored = affirmative_score(records[a], records[b], cosine)
        if scored is not None:
            edges[a,b] = scored[0]
    predictions[split] = {
        name: {(indexed[a],indexed[b]) for a,b in predicted_pairs(groups)} - gold
        for name,groups in (("production",seed),("hybrid",augmented_groups(records,seed,edges)))}
stats = {}
for name in predictions["full"]:
    full = predictions["full"][name]
    pooled = predictions["dev"][name] | predictions["held"][name]
    cross = {pair for pair in full if (pair[0] in dev) != (pair[1] in dev)}
    within = full-cross
    stats[name] = dict(full_fp=len(full), split_fp=len(pooled), cross_split_fp=len(cross),
                       within_split_added=len(within-pooled), within_split_lost=len(pooled-within),
                       difference=len(full)-len(pooled))
(root/"outputs/cora-fp-decomposition.json").write_text(json.dumps(stats,indent=2)+"\n")
