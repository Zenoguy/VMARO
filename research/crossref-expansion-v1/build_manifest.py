import collections
import csv
import datetime as dt
import hashlib
import html
import json
import re
from pathlib import Path

root=Path(__file__).resolve().parent
logs=[r for n in ("retrieval_log.json","extra_retrieval_log.json") for r in json.loads((root/n).read_text())]
captures={r["id"]:r for r in logs}
assert len(captures)==len(logs)
for r in captures.values():
    if r["snapshot"]:
        assert hashlib.sha256((root/r["snapshot"]).read_bytes()).hexdigest()==r["sha256"]
selection=json.loads((root/"frame_selection.json").read_text())
claimants=json.loads((root/"claimants.json").read_text())
pilot=json.loads((root/"pilot_ids.json").read_text())
excluded={
    **dict.fromkeys(("A01","A02","A03","A04"),"Supplemental data, figures, or appendix rather than a preprint manuscript. Excluded from version and hard-negative denominators."),
    **dict.fromkeys(("A21","A22","A24"),"Repository title reports removal for policy violations. Manuscript identity cannot be reviewed."),
    "A23":"Both endpoints are posted-content. No published version established for this pair.",
}
unresolved={
    "A07":"Material title and scope change from the early deposition. Check versions v1–v3 against the publication and classify their chronology.",
    "A29":"Crossref publication works endpoint returned HTTP 404. Author-index records show title variants and alternate identifiers, but publication DOI and version role remain unverified.",
    "C-A14-1":"Separate medRxiv claimant named in publication metadata. Verify manuscript independently of registry or Crossref-sourced ORCID entries.",
}
with (root/"evidence/observations.tsv").open(newline="") as f:
    observed={r["candidate_id"]:r for r in csv.DictReader(f,delimiter="\t")}
observation_time=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
for cid,o in observed.items():
    o["recorded_utc"]=observation_time
    o["verification_type"]="Assistant inspection of public sources. Author review pending."
    keys=[cid+"-evidence"]
    if cid.startswith("C-"):
        keys.append("A19-evidence")
    if cid.startswith("B"):
        keys.append(cid+"-repository")
    if cid.startswith("D"):
        for b in ("B02","B03") if cid in {"D01","D02"} else ("B04","B05"):
            keys.extend([b+"-evidence",b+"-repository"])
    o["candidate_capture_refs"]=[captures[k] for k in keys if k in captures]
(root/"independent_evidence.json").write_text(json.dumps(list(observed.values()),indent=2)+"\n")

def clean(s):
    return " ".join(re.sub(r"<[^>]+>","",html.unescape(s or "")).split())

def date_crossref(m,names):
    for k in names:
        parts=(m.get(k) or {}).get("date-parts",[[]])[0]
        if parts:
            return "-".join(str(v).zfill(4 if i==0 else 2) for i,v in enumerate(parts)),k
    return None,None

def record(doi,key,role):
    c=captures[key]
    result=dict(record_id=f"doi:{doi}",doi=doi,role_in_source=c["source"],landing_url=f"https://doi.org/{doi}",
                capture=c,title=None,authors=[],date=None,date_field=None,venue=None,work_type=None,
                crossref_relationships=None,other_registry_relationships=None)
    if c["http_status"]!="200":
        return result
    payload=json.loads((root/c["snapshot"]).read_text())
    if c["source"]=="Crossref":
        m=payload["message"]
        assert m["DOI"].lower()==doi, (key,m["DOI"],doi)
        result.update(title=clean(next(iter(m.get("title") or []),"")),
                      authors=[" ".join(filter(None,[a.get("given"),a.get("family") or a.get("name")])).strip()
                               for a in m.get("author",[])],
                      venue=clean(next(iter(m.get("container-title") or []),m.get("group-title") or
                                       (m.get("publisher") if role=="preprint" else "") or "")),
                      work_type=m.get("type"),crossref_relationships=m.get("relation",{}))
        dates=("posted","published","published-online","issued") if role=="preprint" else ("published","published-online","published-print","issued")
        result["date"],result["date_field"]=date_crossref(m,dates)
    else:
        m=payload["data"]["attributes"]
        assert m["doi"].lower()==doi
        dates={a["dateType"]:a["date"] for a in m.get("dates",[]) if a.get("date")}
        key_date=next((k for k in ("Submitted","Issued","Available","Created") if k in dates),None)
        result.update(title=clean(m["titles"][0]["title"]),authors=[a["name"] for a in m["creators"]],
                      venue="arXiv",work_type=m["types"]["resourceTypeGeneral"],landing_url=m.get("url"),
                      date=dates.get(key_date) or str(m.get("publicationYear") or ""),date_field=key_date or "publicationYear",
                      other_registry_relationships=m.get("relatedIdentifiers",[]))
    result["authors"]=[a for a in result["authors"] if a]
    return result

records={}
entries=[]
def pair(cid,category,pre,pub,pre_snap,pub_snap,case_id=None,extra=None):
    for doi,key,role in ((pre,pre_snap,"preprint"),(pub,pub_snap,"publication")):
        if doi not in records:
            records[doi]=record(doi,key,role)
    a,b=(records[k] for k in (pre,pub))
    p,q=(r["crossref_relationships"] for r in (a,b))
    def claims(rel,kind,target):
        return any(v.get("id-type")=="doi" and v.get("id","").lower().removeprefix("https://doi.org/")==target
                   for v in (rel or {}).get(kind,[]))
    direct=claims(p,"is-preprint-of",pub)
    reverse=claims(q,"has-preprint",pre)
    status=("Explicit Crossref edge observed" if direct or reverse else
            "Crossref publication has no matching edge; preprint is DataCite" if a["capture"]["source"]=="DataCite" and q is not None else
            "Unresolved endpoint" if p is None or q is None else "No explicit Crossref edge on captured endpoints")
    ev=observed.get(cid)
    label=ev["label"] if ev else ("Not adjudicated (excluded)" if cid in excluded else "Ambiguous/unresolved")
    incomplete=[f"{role} {field}" for role,r in (("preprint",a),("publication",b)) for field in ("title","authors","date","venue") if not r[field]]
    review=ev["observation"] if ev else excluded.get(cid) or unresolved.get(cid)
    if not review:
        review=("Verify whether the repository record is a manuscript, a version alias, or an ancillary object and review each claimant independently."
                if category=="C" or cid in {"A25","A26","A27","A28","A30","A31","A32"}
                else "Find an independent version statement or inspect both authoritative records.")
    entries.append(dict(candidate_id=cid,category=category,preprint_doi=pre,publication_doi=pub,
                        case_id=case_id or cid,screen_status="Excluded" if cid in excluded else "Under author review",
                        evidence_label=label, evidence_confidence=ev["confidence"] if ev else "Unresolved" if cid not in excluded else None,
                        metadata_status=status,preprint_claims_publication=direct,publication_claims_preprint=reverse,
                        incomplete_fields=incomplete,evidence_id=cid if ev else None,review_note=review,selection=extra))

for r in selection["selected"]:
    cid=r["candidate_id"]
    pair(cid,"A",r["pre"],r["pub"],cid+"-pre",cid+"-pub",extra=dict(prefix=r["prefix"],order_sha256=r["selection_hash"]))
for c in claimants:
    pair(c["candidate_id"],"C",c["pre"],c["pub"],c["candidate_id"]+"-pre",c["anchor"]+"-pub",case_id=c["anchor"])
for cid,arxiv,pub in pilot:
    pair(cid,"B",f"10.48550/arxiv.{arxiv}",pub,cid+"-pre",cid+"-pub",extra=dict(registration_agency_capture=cid+"-agency"))
pilots={r["candidate_id"]:r for r in entries if r["category"]=="B"}
for i,(a,b) in enumerate((("B02","B03"),("B03","B02"),("B04","B05"),("B05","B04")),1):
    pair(f"D{i:02}","D",pilots[a]["preprint_doi"],pilots[b]["publication_doi"],a+"-pre",b+"-pub",case_id="D-residual" if i<=2 else "D-region",
         extra=dict(preprint_context=a,publication_context=b))

active=[r for r in entries if r["screen_status"]!="Excluded"]
assert len({(r["preprint_doi"],r["publication_doi"]) for r in entries})==len(entries)
assert not set(selection["reserved"])&records.keys()

def components(links):
    groups={}
    for a,b in links:
        g=groups.get(a,{a})|groups.get(b,{b})
        groups.update(dict.fromkeys(g,g))
    return groups
blocks=components((r["preprint_doi"],r["publication_doi"]) for r in active)
works=components((r["preprint_doi"],r["publication_doi"]) for r in active if r["evidence_label"]=="Confirmed same work")
work_number={a:f"W{i:03}" for i,a in enumerate(sorted({min(v) for v in works.values()}),1)}
block_number={a:f"K{i:03}" for i,a in enumerate(sorted({min(v) for v in blocks.values()}),1)}
for r in entries:
    a,b=(r[k] for k in ("preprint_doi","publication_doi"))
    r["dependency_block"]=block_number[min(blocks[a])] if a in blocks and r in active else None
    r["preprint_review_work_id"]=work_number[min(works[a])] if a in works else None
    r["publication_review_work_id"]=work_number[min(works[b])] if b in works else None
(root/"candidate_manifest.json").write_text(json.dumps(entries,indent=2)+"\n")
(root/"records.json").write_text(json.dumps(list(records.values()),indent=2)+"\n")
flat=[]
for r in entries:
    x={k:(" | ".join(v) if isinstance(v,list) else json.dumps(v,ensure_ascii=False) if isinstance(v,dict) else v)
       for k,v in r.items()}
    for role in ("preprint","publication"):
        info=records[r[role+"_doi"]]
        for k in ("title","authors","date","date_field","venue","work_type","landing_url","crossref_relationships","other_registry_relationships"):
            value=info[k]
            x[f"{role}_{k}"]="; ".join(value) if isinstance(value,list) and k=="authors" else json.dumps(value,ensure_ascii=False) if isinstance(value,(dict,list)) else value
        for k in ("url","retrieved_utc","http_status","snapshot","sha256"):
            x[f"{role}_capture_{k}"]=info["capture"][k]
    ev=observed.get(r["candidate_id"],{})
    x.update(evidence_url=ev.get("source_url"),evidence_other_url=ev.get("additional_url"))
    flat.append(x)
with (root/"candidate_manifest.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in flat for k in r)))
    w.writeheader();w.writerows(flat)
(root/"outputs/workbook_data.json").write_text(json.dumps(dict(candidates=flat,evidence=list(observed.values())),indent=2)+"\n")
summary=dict(leads=len(entries),screened_in=len(active),records_all=len(records),
             records_screened_in=len(blocks),unique_dois_all=len(records),unique_dois_screened_in=len(blocks),
             confirmed_distinct_positive_works=len(work_number),dependency_blocks=len(block_number),
             labels=dict(collections.Counter(r["evidence_label"] for r in entries)),
             categories={c:dict(collections.Counter(r["evidence_label"] for r in entries if r["category"]==c)) for c in "ABCD"},
             incomplete_screened_in=sum(bool(r["incomplete_fields"]) for r in active),
             competing_or_related_claim_publications=len({c["anchor"] for c in claimants}),
             capture_statuses=dict(collections.Counter(r["http_status"] for r in logs)),
             unresolved_ids=[r["candidate_id"] for r in active if r["evidence_label"]=="Ambiguous/unresolved"])
(root/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
