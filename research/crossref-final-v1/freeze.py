"""Freeze the expanded case panel from the two preserved discovery catalogues."""
import csv
import hashlib
import json
import pathlib
import re
import subprocess
from collections import Counter, defaultdict
from itertools import combinations
from openpyxl import load_workbook

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / "cache"
PIN = "e26567fb9a9e478e98fa63e5b74e15b095802341"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n")

def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def pair(a, b):
    return tuple(sorted((a, b)))

class Components:
    def __init__(self):
        self.parent = {}
    def find(self, v):
        self.parent.setdefault(v, v)
        while self.parent[v] != v:
            v = self.parent[v]
        return v
    def join(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parent[max(a, b)] = min(a, b)

def verify_manifest(directory):
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split("  ", 1)
        assert digest(directory / name) == sha, name

def project(r, role, base, round_no):
    key = role + "_"
    doi = r[key + "doi"].strip().casefold()
    assert re.fullmatch(r"10\.\d{4,9}/\S+", doi), doi
    path = base / r[key + "capture_snapshot"]
    assert digest(path) == r[key + "capture_sha256"], path
    assert r[key + "capture_http_status"] == "200", path
    raw = json.loads(path.read_text())
    url = r[key + "capture_url"]
    if "api.crossref.org" in url:
        item = raw["message"]
        assert item["DOI"].casefold() == doi
        record = {
            "doi": doi,
            "title": (item.get("title") or [""])[0],
            "authors": [" ".join((a.get("given", ""), a.get("family", ""))).strip()
                        for a in item.get("author", []) if a.get("given") or a.get("family")],
            "source": "CrossRef", "crossref_type": item.get("type"),
            "crossref_relation": item.get("relation"),
        }
        rel_key = key + ("crossref_relationships" if round_no == 1 else "crossref_relation")
        assert (record["crossref_relation"] or {}) == json.loads(r[rel_key] or "{}"), doi
        registry = "Crossref"
    else:
        assert "api.datacite.org" in url, url
        item = raw["data"]["attributes"]
        assert item["doi"].casefold() == doi
        record = {"doi": doi, "title": (item.get("titles") or [{"title": ""}])[0]["title"],
                  "authors": [a.get("name", "") for a in item.get("creators", []) if a.get("name")],
                  "source": "arXiv" if doi.startswith("10.48550/arxiv.") else "DataCite",
                  "crossref_type": None}
        registry = "DataCite"
    provenance = {"doi": doi, "registry": registry, "source": record["source"],
                  "snapshot": str(path.relative_to(ROOT)), "snapshot_sha256": digest(path),
                  "endpoint": url, "captured_utc": r[key+"capture_retrieved_utc"],
                  "date": r[key+"date"], "date_field": r[key+"date_field"],
                  "venue": r[key+"venue"], "metadata_type": r[key+("work_type" if round_no==1 else "type")]}
    assert record["title"], doi
    return record, provenance

def main():
    assert not (OUT / "FREEZE.sha256").exists(), "Frozen dataset exists"
    v1 = CACHE / "crossref-expansion-v1"
    v2 = CACHE / "crossref-expansion-round2"
    auth1 = CACHE / "crossref-round2-preflight"
    auth2 = CACHE / "crossref-round2-independent-review" / "crossref_round2_reviewer1_completed.xlsx"
    for p in (v1, v2, auth1):
        verify_manifest(p)
    first = {r["candidate_id"]: r for r in read_csv(auth1 / "verified_v1_adjudications.csv")}
    wb = load_workbook(auth2, read_only=True, data_only=True)
    sheet = wb["Review queue"]
    second = {}
    for values in list(sheet.values)[1:]:
        cid, _, _, _, decision, other, final, shared, a, b, rationale = values[:11]
        assert not any((other, final, shared))
        assert cid not in second and decision and rationale
        second[cid] = (decision, rationale, a.casefold(), b.casefold())
    wb.close()
    assert Counter(x[0] for x in second.values()) == {"Confirmed same work":23,"Confirmed different works":4,"Unresolved":1}
    assert Counter(x["reporting_scope"] for x in first.values()) == {"same_work":13,"ancillary_supplement_negative":10,"excluded_unresolved":2}
    aliases = {"A30":"C-A30-1", "C-A32-1":"A32", "C-A25-1":"A25", "C-A26-1":"A26","C-A28-1":"A28"}
    archives = {"A30","C-A30-1","A32","C-A32-1","R2-A05","R2-A11"}
    ledger, records, provenance, cases = [], {}, {}, defaultdict(set)
    source_rows = {}
    for round_no, base in [(1,v1),(2,v2)]:
        for r in read_csv(base/"candidate_manifest.csv"):
            cid = r["candidate_id"]
            a,b = (r[x+"_doi"].strip().casefold() for x in ("preprint","publication"))
            if round_no == 1:
                if cid in first:
                    f=first[cid]
                    assert (a,b)==(f["preprint_doi"].casefold(),f["publication_doi"].casefold())
                    label, authority = f["supervisor_label"], "Round 1 supervisor"
                    rationale = " | ".join(f[k] for k in ("reviewer_1_rationale","reviewer_2_rationale","supervisor_rationale"))
                    evidence = " | ".join(filter(None,[r["evidence_url"],r["evidence_other_url"],f["supervisor_source_urls"]]))
                else:
                    label, authority = r["evidence_label"], "Round 1 independent evidence (first pass)"
                    rationale, evidence = r["review_note"], " | ".join(filter(None,[r["evidence_url"],r["evidence_other_url"]]))
            else:
                label,rationale,sa,sb=second[cid]
                assert (a,b)==(sa,sb)
                authority="Round 2 single reviewer"
                evidence=" | ".join(filter(None,[r["independent_source"],r["secondary_source"]]))
            if label == "Confirmed same work":
                category="archival_retrospective" if cid in archives else "version_positive"
            elif label=="Confirmed different works":
                category="ancillary_negative" if round_no==1 and cid in first else "ordinary_negative"
            else:
                category="screened_out" if label=="Not adjudicated (excluded)" else "unresolved"
            status="scored"
            reason=""
            if category in {"screened_out","unresolved"}:
                status,reason="excluded",category
            elif cid in aliases:
                status,reason="excluded","same-object DOI alias; canonical comparison "+aliases[cid]
            elif cid=="A29":
                status,reason="excluded","publication endpoint HTTP 404; incomplete frozen record"
            case=f"R{round_no}:{r['case_id']}"
            ledger.append(dict(candidate_id=cid,round=round_no,case_id=case,preprint_doi=a,publication_doi=b,
                               original_decision=label,authority=authority,category=category,status=status,
                               exclusion_reason=reason,rationale=rationale,evidence_urls=evidence,
                               chronology_flag=("revision after Epub" if cid=="C-A07-2" else
                                                "repository/chronology stratum" if cid in archives else "")))
            source_rows[cid]=r
            if status!="scored":
                continue
            for role in ("preprint","publication"):
                rec, prov=project(r,role,base,round_no)
                doi=rec["doi"]
                if doi in records:
                    assert rec==records[doi] and prov==provenance[doi], doi
                records[doi]=rec
                provenance[doi]=prov
                cases[case].add(doi)
    assert len(ledger)==81 and len({pair(r["preprint_doi"],r["publication_doi"]) for r in ledger})==81
    assert len(first)==25 and len(second)==28
    assert len([r for r in ledger if r["authority"].endswith("(first pass)") and r["status"]=="scored"])==20
    scored=[r for r in ledger if r["status"]=="scored"]
    # Recheck the historical Crossref reservations and the Round 2 reserve screen.
    hist=CACHE/"baseline-task2"/"archive"/"investigator"/"crossref"
    historical=set()
    for file in [hist/"preprint.json",hist/"publication.json",hist/"nature-other-preprint.json",*hist.glob("target-*.json")]:
        historical.add(json.loads(file.read_text())["message"]["DOI"].casefold())
    selected=json.loads((hist/"selected.json").read_text())
    for row in selected["isolated"]:
        historical.update(x.casefold() for x in row)
    historical.update(x.casefold() for x in selected["multiple_targets"])
    assert not historical & set(records)
    audit=read_csv(v2/"deduplication_audit.csv")
    assert len(audit)==28 and all(r["prior_doi_or_version_stem_collision"]=="False" and r["possible_prior_alias"]=="False" for r in audit)
    # Exact DOI identity and explicit adjudicated positive components, independent of candidate metadata.
    works=Components()
    dep=Components()
    for doi in records:
        works.find(doi)
        dep.find(doi)
    for r in scored:
        a,b=r["preprint_doi"],r["publication_doi"]
        if r["original_decision"]=="Confirmed same work":
            works.join(a,b)
        dep.join(a,b)
    for members in cases.values():
        for a,b in combinations(sorted(members),2):
            dep.join(a,b)
    # The original dependency IDs encode shared work and deliberate contrast blocks.
    original_blocks=defaultdict(set)
    for r in scored:
        if r["round"]==1:
            original_blocks[source_rows[r["candidate_id"]]["dependency_block"]].update((r["preprint_doi"],r["publication_doi"]))
    for members in original_blocks.values():
        for a,b in combinations(sorted(members),2):
            dep.join(a,b)
    work_ids={root:f"W{i:03}" for i,root in enumerate(sorted({works.find(d) for d in records}),1)}
    block_ids={root:f"K{i:03}" for i,root in enumerate(sorted({dep.find(d) for d in records}),1)}
    for r in scored:
        a,b=r["preprint_doi"],r["publication_doi"]
        r["work_a"]=work_ids[works.find(a)]
        r["work_b"]=work_ids[works.find(b)]
        r["dependency_block"]=block_ids[dep.find(a)]
        assert (r["work_a"]==r["work_b"])==(r["original_decision"]=="Confirmed same work")
        assert dep.find(a)==dep.find(b)
        r["registry_stratum"]="mixed registry" if records[a]["source"]!=records[b]["source"] else "Crossref only"
    for r in ledger:
        for k in ("work_a","work_b","dependency_block","registry_stratum"):
            r.setdefault(k,"")
    original={case:[records[d] for d in sorted(members)] for case,members in sorted(cases.items())}
    masked={case:[{k:v for k,v in r.items() if k!="crossref_relation"} for r in rows] for case,rows in original.items()}
    assert all([{k:v for k,v in r.items() if k!="crossref_relation"} for r in rows]==masked[case] for case,rows in original.items())
    assert all("crossref_relation" not in r for rows in masked.values() for r in rows)
    source_files=[v1/"candidate_manifest.csv",v2/"candidate_manifest.csv",auth1/"verified_v1_adjudications.csv",
                  auth1/"crossref_author_review_supervisor_completed.xlsx",auth1/"provenance.json",auth2,
                  v1/"EXPERIMENT_DESIGN.md",v1/"research/protocols/crossref_expansion_v1.md",
                  v2/"deduplication_audit.csv",v1/"SHA256SUMS",v2/"SHA256SUMS",auth1/"SHA256SUMS"]
    dump(OUT/"source_provenance.json",{str(p.relative_to(ROOT)):digest(p) for p in source_files})
    dump(OUT/"records.json",[dict(provenance[d],work_id=work_ids[works.find(d)],dependency_block=block_ids[dep.find(d)]) for d in sorted(records)])
    dump(OUT/"original_inputs.json",original)
    dump(OUT/"masked_inputs.json",masked)
    write_csv(OUT/"eligibility_ledger.csv",ledger)
    write_csv(OUT/"scored_pairs.csv",scored)
    src=subprocess.check_output(["git","show",f"{PIN}:utils/multi_api_fetcher.py"],cwd=ROOT)
    assert src==(ROOT/"utils/multi_api_fetcher.py").read_bytes()
    (OUT/"pinned_matcher.py").write_bytes(src)
    counts=dict(ledger_rows=len(ledger),scored_pairs=len(scored),records=len(records),cases=len(cases),
                dependency_blocks=len(block_ids),positive_works=len({r["work_a"] for r in scored if r["original_decision"]=="Confirmed same work"}),
                ordinary_negative_blocks=len({r["dependency_block"] for r in scored if r["category"]=="ordinary_negative"}),
                scored_categories=dict(Counter(r["category"] for r in scored)),
                all_categories=dict(Counter(r["category"] for r in ledger)),
                authority=dict(Counter(r["authority"] for r in scored)),pinned_matcher_commit=PIN,
                main_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                bootstrap_draws=4000,bootstrap_seed=20261218, historical_reserved_doi_count=len(historical),
                unique_pairs=True,cross_round_doi_overlap=0)
    r1={r["preprint_doi"] for r in ledger if r["round"]==1}|{r["publication_doi"] for r in ledger if r["round"]==1}
    r2={r["preprint_doi"] for r in ledger if r["round"]==2}|{r["publication_doi"] for r in ledger if r["round"]==2}
    assert not r1&r2
    dump(OUT/"freeze_summary.json",counts)
    files=["freeze.py","eligibility.md","source_provenance.json","records.json","original_inputs.json","masked_inputs.json","eligibility_ledger.csv","scored_pairs.csv","pinned_matcher.py","freeze_summary.json"]
    (OUT/"FREEZE.sha256").write_text("".join(f"{digest(OUT/f)}  {f}\n" for f in files))
    print(json.dumps(counts,indent=2))
if __name__=="__main__":
    main()
