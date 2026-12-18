import collections
import datetime as dt
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
source = root.parent / "crossref-expansion-v1"
candidates = json.loads((source / "candidate_manifest.json").read_text())
records = {r["doi"]: r for r in json.loads((source / "records.json").read_text())}
evidence = {r["candidate_id"]: r for r in json.loads((source / "independent_evidence.json").read_text())}
active = [r for r in candidates if r["evidence_label"] == "Ambiguous/unresolved" and r["screen_status"] != "Excluded"]
priority = {"A07", "C-A14-1", "A25", "A26", "A27", "A28", "A29"}
assert len(active) == len({r["candidate_id"] for r in active}) == 25 and priority <= {r["candidate_id"] for r in active}

questions = {
    "A06": "Does the publisher or Research Square identify v1 as the accepted version of the BMC Plant Biology article? Compare byline and study scope.",
    "A07": "Is v1 an earlier manuscript of the published atlas, or a distinct work? Compare its lactate-focused scope with v2, v3 and the final article.",
    "A08": "Can the publisher or Research Square confirm the journal article is the final version of v1? Check the exact DOI and scope.",
    "A09": "Does the publisher or Preprints.org identify 202305.2059 v1 as the version underlying the journal article? Verify both identifiers on an authoritative page.",
    "A11": "Does the Energies article or Preprints.org identify the September 2023 manuscript as an earlier version? Verify scope and byline.",
    "A12": "Does the 2020 deposit precede the published Energies article as the same manuscript? Check the publisher or repository version statement and compare scope.",
    "A25": "What does Figshare v3 contain: an article manuscript, a version alias, or supplementary files? Compare v3 with the unversioned object, v2 and the article.",
    "A26": "What does Figshare v1 contain: a manuscript or ancillary material? Check the repository files and whether the unversioned DOI identifies the same object.",
    "A27": "Is Figshare 27068230 a deposited article manuscript, an ancillary object, or a repository copy with another role? Compare the actual files with the Diabetes Spectrum article.",
    "A28": "Does Figshare v2 contain the manuscript or supplemental material? Compare v2 with v1 and the unversioned record, and identify which files changed.",
    "A29": "Identify what 10.17613/cv0k-1m39 resolves to and whether it is a publication of the same work. The archived works endpoint returned 404. Verify venue, authors and role from an independent source.",
    "A30": "Is the unversioned repository DOI an author manuscript, an archived copy of the article, or a different object? Resolve it against the v1 repository record and the 2015 publication.",
    "A31": "Is the unversioned repository DOI a version of the encyclopedia entry or an ancillary object? Compare the archived copy, v1 and the published entry.",
    "A32": "Is the v1 repository deposit the manuscript of the published book chapter? Check the unversioned repository DOI and verify the object type and chronology.",
    "C-A07-1": "Is Research Square v2 a revision of the same manuscript underlying the journal article? Compare what changed from v1 to v2 to v3.",
    "C-A07-2": "Does v3 correspond to the journal article or only share its title? Verify the version-of-record statement, scope and byline.",
    "C-A14-1": "Is the medRxiv manuscript a version of the JMIR article or a separate claimant? Compare the study, sample and byline with the separately evidenced JMIR preprint and final article.",
    "C-A25-1": "Does the unversioned Figshare identifier resolve to v3, another version or a different object? Check the actual files and classify its role relative to the article.",
    "C-A25-2": "Are the v2 files a manuscript or supplements? Check whether v2 and v3 change the manuscript itself or only the ancillary materials.",
    "C-A26-1": "Does the unversioned Figshare identifier point to the same v1 files or a different version? Verify whether the content is a manuscript or supplementary material.",
    "C-A28-1": "Does the unversioned Figshare identifier point to v2, another revision or a different object? Check the article versus supplement roles of the files.",
    "C-A28-2": "Does Figshare v1 contain a manuscript or ancillary files? Compare the version history and files with v2 and the journal article.",
    "C-A30-1": "Does repository v1 contain the same currently published article, an earlier manuscript, or a distinct object? Compare it with the unversioned DOI and article.",
    "C-A31-1": "Does v1 contain an author manuscript or deposited copy of the encyclopedia entry? Check the version history against the unversioned DOI.",
    "C-A32-1": "Does the unversioned repository DOI resolve to v1 or another object? Compare the files and the book chapter's stated version.",
}
publisher = {"A06","A08","A09","A11","A12","A29"}
supplement = {"A25","A26","A27","A28","C-A25-1","C-A25-2","C-A26-1","C-A28-1","C-A28-2"}
competing = {r["candidate_id"] for r in active if r["category"]=="C" or
             r["case_id"] in {"A07","A25","A26","A28","A30","A31","A32"}}
version = (competing | {"A29"})
assert set(questions) == {r["candidate_id"] for r in active}

def dates(m):
    fields = {}
    for key in ("posted", "published", "published-online", "published-print", "issued"):
        values = (m.get(key) or {}).get("date-parts", [[]])
        if values and values[0]:
            fields[key] = "-".join(str(n).zfill(4 if i==0 else 2) for i,n in enumerate(values[0]))
    return fields

def record_row(cid,role,doi):
    r=records[doi]
    cap=r["capture"]
    raw={}
    if cap["http_status"]=="200":
        raw=json.loads((source/cap["snapshot"]).read_text())["message"]
    all_dates=dates(raw)
    date=r["date"]
    return dict(candidate=cid,role=role,doi=doi,title=r["title"],authors="; ".join(r["authors"]),
                date=date,date_field=r["date_field"],publisher=raw.get("publisher"),
                venue=r["venue"],work_type=r["work_type"],other_dates=all_dates,
                landing_url=r["landing_url"],capture_url=cap["url"],capture_date=cap["retrieved_utc"],
                capture_status=cap["http_status"],snapshot=cap["snapshot"],snapshot_sha256=cap["sha256"])

queue=[]
doi_rows=[]
links=[]
for candidate in active:
    cid=candidate["candidate_id"]
    flags=[name for name,group in (
        ("Publisher verification",publisher),("Version verification",version),
        ("Supplement verification",supplement),("Competing-claimant review",competing)
    ) if cid in group]
    queue.append(dict(id=cid,case=candidate["case_id"],priority=cid in priority,flags=flags,
        question=questions[cid],preprint=candidate["preprint_doi"],publication=candidate["publication_doi"]))
    for role in ("preprint","publication"):
        doi=candidate[role+"_doi"]
        row=record_row(cid,role,doi)
        doi_rows.append(row)
        links.append(dict(candidate=cid,role=role,kind="DOI landing link for review",
                          url=row["landing_url"],observed=None,
                          note="Source destination. Check the page and record evidence actually used."))
        links.append(dict(candidate=cid,role=role,kind="Archived metadata retrieval",
                          url=row["capture_url"],observed=row["capture_date"],
                          note=f"HTTP {row['capture_status']}. Captured metadata provenance."))
    if cid=="C-A14-1":
        related=evidence["A14"]
        links.append(dict(candidate=cid,role="Related claimant A14",kind="Existing independent evidence for comparator",
                          url=related["source_url"],observed=related["recorded_utc"],
                          note="Supports the JMIR claimant. Verify the medRxiv claimant separately. Timestamp is the original evidence-record time."))
    if cid=="A29":
        links.append(dict(candidate=cid,role="Publication lead",kind="Existing author-index lead from v1",
                          url="https://orcid.org/0009-0009-0352-7506",observed=None,
                          note="Previously cited in the v1 feasibility report. Evidence timestamp was not recorded. Check original publisher or institutional record."))
queue.sort(key=lambda r:(not r["priority"],r["id"]))
counts=collections.Counter(flag for row in queue for flag in row["flags"])
assert all(row["flags"] for row in queue)
(root/"review_data.json").write_text(json.dumps(dict(queue=queue,records=doi_rows,links=links,
    counts=dict(counts),priority_count=len(priority),source_candidates_sha256=hashlib.sha256((source/"candidate_manifest.json").read_bytes()).hexdigest()),indent=2)+"\n")
print(dict(counts))
