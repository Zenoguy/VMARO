"""Replay VMARO's deduplicator against observed bibliographic records."""
import argparse
import ast
import csv
import hashlib
import itertools
import json
import random
import re
import statistics
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED_SHA = "c9208aa7aa8f0d51d11278e724751b80fdff7fa4b790a0c47053e7fe22ccd273"
CAPS = (5, 10, 20)
SEED = 20261116
REPLAYS = 1000


def shipped_rule(repo):
    source = (repo / "utils" / "multi_api_fetcher.py").read_bytes()
    fingerprint = hashlib.sha256(source.replace(b"\r\n", b"\n")).hexdigest()
    if fingerprint != EXPECTED_SHA:
        raise RuntimeError(f"Expected the pinned VMARO source. Found {fingerprint}.")
    tree = ast.parse(source)
    fetcher = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                   and node.name == "MultiAPIFetcher")
    method = next(node for node in fetcher.body if isinstance(node, ast.FunctionDef)
                  and node.name == "_deduplicate")
    module = ast.Module(body=[method], type_ignores=[])
    symbols = {"re": re, "List": list, "Dict": dict}
    exec(compile(module, "utils/multi_api_fetcher.py", "exec"), symbols)
    return lambda records: symbols["_deduplicate"](None, records)


def normalized_title(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.sub(r"[^\w\s]", "", value).split())


def canonical_doi(value):
    value = value.strip().casefold()
    return re.sub(r"^(https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value)


def first_by(records, key):
    seen, kept = set(), []
    for item in records:
        label = key(item)
        if label and label in seen:
            continue
        seen.add(label)
        kept.append(item)
    return kept


def guarded(records):
    unique = first_by(records, lambda row: canonical_doi(row["doi"]))
    blocks = defaultdict(list)
    for row in unique:
        key = (normalized_title(row["title"]), normalized_title(row["first_author"]))
        if all(key):
            blocks[key].append(row)
    removed = set()
    for block in blocks.values():
        dois = {canonical_doi(row["doi"]) for row in block} - {""}
        preprint = {doi for doi in dois if doi.startswith("10.48550/arxiv.")}
        if len(dois - preprint) <= 1 and len(preprint) <= 1:
            removed.update(row["record_id"] for row in block[1:])
    return [row for row in unique if row["record_id"] not in removed]


def token_similarity(left, right):
    tokens = lambda value: set(re.findall(r"\w+", unicodedata.normalize("NFKC", value).casefold()))
    a, b = tokens(left), tokens(right)
    return len(a & b) / len(a | b)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def project(records, mode):
    return [dict(row, doi=row["venue_doi"] or
                 (row["arxiv_doi"] if mode == "both_dois" else ""))
            for row in records]


def run(repo, output):
    with (HERE / "data" / "records.csv").open(encoding="utf-8", newline="") as file:
        records = list(csv.DictReader(file))
    assert len(records) == 50 and len({row["record_id"] for row in records}) == 50
    assert len({row["work_id"] for row in records}) == 26
    native = shipped_rule(repo)
    rules = {
        "VMARO": native,
        "DOI only": lambda rows: first_by(rows, lambda row: canonical_doi(row["doi"])),
        "Title only": lambda rows: first_by(rows, lambda row: normalized_title(row["title"])),
        "DOI + title/author": guarded,
    }

    pairs, totals, batches = [], [], []
    for mode in ("venue_doi_only", "both_dois"):
        rows = project(records, mode)
        for left, right in itertools.combinations(rows, 2):
            if left["source"] == right["source"]:
                continue
            match = left["work_id"] == right["work_id"]
            pair = {"doi_mode": mode, "left": left["record_id"], "right": right["record_id"],
                    "same_work": int(match), "title_jaccard": token_similarity(left["title"], right["title"])}
            pair.update({name: int(len(rule([left, right])) == 1) for name, rule in rules.items()})
            pairs.append(pair)

        relevant_pairs = [row for row in pairs if row["doi_mode"] == mode]
        assert len(relevant_pairs) == 624 and sum(row["same_work"] for row in relevant_pairs) == 24
        for name, rule in rules.items():
            tp = sum(row["same_work"] and row[name] for row in relevant_pairs)
            fp = sum(not row["same_work"] and row[name] for row in relevant_pairs)
            kept = rule(rows)
            works = len({row["work_id"] for row in kept})
            totals.append({"doi_mode": mode, "rule": name, "true_links": tp, "false_links": fp,
                           "missed_links": 24 - tp, "records_kept": len(kept),
                           "works_kept": works, "redundant_records": len(kept) - works})

        generator = random.Random(SEED)
        for trial in range(REPLAYS):
            ordered = rows.copy()
            generator.shuffle(ordered)
            for name, rule in rules.items():
                selected = rule(ordered)
                for cap in CAPS:
                    top = selected[:cap]
                    distinct = len({row["work_id"] for row in top})
                    batches.append({"doi_mode": mode, "trial": trial, "rule": name, "cap": cap,
                                    "distinct_works": distinct, "redundant_slots": len(top)-distinct})

    budgets = []
    for mode, rule, cap in itertools.product(("venue_doi_only", "both_dois"), rules, CAPS):
        counts = [row["distinct_works"] for row in batches
                  if (row["doi_mode"], row["rule"], row["cap"]) == (mode, rule, cap)]
        budgets.append({"doi_mode": mode, "rule": rule, "cap": cap,
                        "mean_distinct": statistics.mean(counts), "min_distinct": min(counts),
                        "max_distinct": max(counts),
                        "runs_with_redundancy": sum(count < cap for count in counts)})
    lexical = []
    for threshold in (0.50, 0.65, 0.80, 0.95, 1.00):
        cases = [row for row in pairs if row["doi_mode"] == "venue_doi_only"]
        matches = [case for case in cases if case["title_jaccard"] >= threshold]
        tp = sum(case["same_work"] for case in matches)
        lexical.append({"threshold": threshold, "true_links": tp,
                        "false_links": len(matches) - tp, "missed_links": 24 - tp})

    output.mkdir(parents=True, exist_ok=True)
    for filename, data in (("pair_predictions.csv", pairs), ("dedup_summary.csv", totals),
                           ("cap_trials.csv", batches), ("cap_summary.csv", budgets),
                           ("lexical_thresholds.csv", lexical)):
        write_csv(output / filename, data)
    manifest = {"input_sha256": hashlib.sha256((HERE / "data" / "records.csv").read_bytes()).hexdigest(),
                "vmaro_fetcher_sha256_lf": EXPECTED_SHA, "replay_seed": SEED, "replays_per_mode": REPLAYS,
                "caps": list(CAPS), "records": len(records), "works": 26, "positive_cross_source_pairs": 24}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--output", default=HERE / "results", type=Path)
    config = parser.parse_args()
    run(config.repo, config.output)
