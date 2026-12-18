import collections as c,csv,datetime as dt,difflib,hashlib,html,json,re,unicodedata
from pathlib import Path

root=Path(__file__).resolve().parent
old=root.parent/"crossref-expansion-v1"
def loads(path):return json.loads(path.read_text())
def dump(name,obj):(root/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
def doi(s):return re.sub(r"^https?://(?:dx\.)?doi\.org/","",(s or "").strip().lower())
def stem(s):return re.sub(r"(?:[/._-]v\d+|(?<=\d)v\d+)$","",doi(s))
def clean(s):return " ".join(re.sub(r"<[^>]+>","",html.unescape(s or "")).split())
def norm(s):return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",clean(s)).casefold()))
def one(s):return s[0] if isinstance(s,list) and s else s if isinstance(s,str) else ""
def date(m,role):
    keys=("posted","published","issued") if role=="preprint" else ("published","published-online","published-print","issued")
    for k in keys:
        parts=(m.get(k) or {}).get("date-parts",[[]])[0]
        if parts:return "-".join(str(v).zfill(4 if i==0 else 2) for i,v in enumerate(parts)),k
    return None,None
logs=[r for f in sorted(root.glob("*_requests.json")) for r in loads(f)]
capture={r['id']:r for r in logs}
assert len(capture)==len(logs)
for r in logs:
    if r["snapshot"]:assert hashlib.sha256((root/r["snapshot"]).read_bytes()).hexdigest()==r["sha256"]

def metadata(*keys):
    for key in keys:
        cpt=capture.get(key)
        if cpt and cpt["http_status"]=="200":
            doc=loads(root/cpt["snapshot"])
            return doc["data"]["attributes"] if cpt["source"]=="DataCite" else doc["message"],cpt
    return {},capture.get(keys[-1])

def record(d,role,keys,fallback=None,repository=None):
    m,ref=metadata(*keys)
    reg=ref and ref['source']
    if m and reg=="DataCite":
        assert doi(m["doi"])==d
        names=[x["name"] for x in m.get("creators",[])]
        dat=next((x["date"] for x in m.get("dates",[]) if x["dateType"]=="Submitted"),None) or str(m.get("publicationYear") or "")
        return dict(doi=d,title=clean(one([x["title"] for x in m["titles"]])),authors=names,date=dat,date_field="submitted or publicationYear",repository=repository if role=="preprint" else None,
                    publisher=m.get("publisher"),venue="arXiv" if repository=="arXiv" else None,
                    type=m.get("types",{}).get("resourceTypeGeneral"),crossref_relation=None,
                    other_registry_relations=m.get("relatedIdentifiers",[]),landing_url=m.get("url"),capture=ref,frame_fallback=False)
    used_fallback=not bool(m) and bool(fallback)
    m=m or fallback or {}
    if m:assert doi(m["DOI"])==d
    dat,key=date(m,role)
    authors=[" ".join(filter(None,[a.get("given"),a.get("family") or a.get("name")])).strip()
             for a in m.get("author",[])]
    return dict(doi=d,title=clean(one(m.get("title"))),authors=[n for n in authors if n],date=dat,date_field=key,
                repository=repository if role=="preprint" else None,publisher=m.get("publisher"),
                venue=clean(one(m.get("container-title"))) or (repository if role=="preprint" else None),
                type=m.get("type"),crossref_relation=m.get("relation") if used_fallback else (m.get("relation",{}) if m else None),
                other_registry_relations=None,landing_url=(m.get("resource",{}).get("primary",{}).get("URL") or m.get("URL") or f'https://doi.org/{d}'),
                capture=ref,frame_fallback=bool(used_fallback))
obs_time=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
with (root/"evidence/observations.tsv").open(newline="") as f:
    observed={r["candidate_id"]:r for r in csv.DictReader(f,delimiter="\t")}
selection=loads(root/"selection.json")
prior=loads(old/"records.json")
reserved=set(selection["reserved_version_stems"])
targets={}
entries=[]
records={}
def add(cid,a,b,frame,case=None,contrast=None,registry_frame=None):
    assert a in records and b in records and a!=b
    assert cid in observed
    pre,pub=records[a],records[b]
    o=observed[cid]
    if contrast is None:
        targets.setdefault(b,f"R2-W{len(targets)+1:02}")
    def directed(rec,kind,other):
        return any(doi(e["id"])==other for e in (rec["crossref_relation"] or {}).get(kind,[]) if e.get("id-type")=="doi")
    forward,reverse=directed(pre,'is-preprint-of',b),directed(pub,'has-preprint',a)
    rel=("Observed Crossref edge" if forward or reverse else
         "No Crossref publication edge; DataCite arXiv preprint" if
         pre['repository']=='arXiv' and pub['crossref_relation'] is not None else
         "Unknown (endpoint unavailable)" if pre['crossref_relation'] is None or pub['crossref_relation'] is None else
         "No usable edge in captured Crossref endpoints")
    gaps=[f"{role} {k}" for role,r in (("preprint",pre),("publication",pub))
          for k in ('title','authors','date','publisher','venue') if not r[k]]
    entries.append(dict(candidate_id=cid,frame=frame,case_id=case or cid,preprint_doi=a,publication_doi=b,
                        contrast_block=contrast,lead_class=o['lead_class'],discipline=o['discipline'],
                        candidate_relation=rel,preprint_asserts_publication=forward,publication_asserts_preprint=reverse,
                        missing_fields=gaps,registry_frame=registry_frame or None,evidence_id=cid,
                        reviewer_1_decision=None,reviewer_2_decision=None,final_adjudication=None,adjudication_rationale=None))
def add_record(d,role,keys,fallback=None,repo=None):
    if d not in records:records[d]=record(d,role,keys,fallback,repo)
repos=dict(copernicus='Copernicus / EGUsphere',preprintsorg='Preprints.org',researchsquare='Research Square',rxiv='bioRxiv',
          socarxiv='SocArXiv',psyarxiv='PsyArXiv',authorea='Authorea',medrxiv='medRxiv',biorxiv='bioRxiv')
for r in selection['selected']:
    cid,a,b=r['candidate_id'],r['pre'],r['pub']
    add_record(a,'preprint',[cid+'-pre-retry',cid+'-pre'],r['pre_index'],repos[r['stratum']])
    add_record(b,'publication',[cid+'-pub-retry',cid+'-pub',cid+'-target'])
    add(cid,a,b,'Crossref repository-prefix sample',registry_frame=r['frame'])
pilot=loads(root/'pilot.json')
pilot=[x for x in pilot if x[0]!="P06"]+[["P07","1908.08345","10.18653/v1/d19-1387","https://aclanthology.org/D19-1387/","natural language processing","NLP"]]
pilot_map={}
for id,num,b,*_ in pilot:
    a='10.48550/arxiv.'+num
    add_record(a,'preprint',[id+'-pre-retry',id+'-pre'],repo='arXiv')
    add_record(b,'publication',[id+'-pub'])
    add(id,a,b,'arXiv + publication source panel')
    pilot_map[id]=(a,b)
for cid,a,b,repo,discipline,block in loads(root/'supplement_ids.json'):
    add_record(a,'preprint',[cid+'-pre'],repo=repo)
    add_record(b,'publication',[cid+'-pub-retry',cid+'-pub','R2-C01-pub' if cid=='R2-C02' else 'R2-C03-pub' if cid in {'R2-C04','R2-C05'} else cid+'-pub'])
    add(cid,a,b,'Multi-version claimant extension' if cid.startswith("R2-C") else 'Targeted repository or institutional discovery',case=block)
for cid,a,b,block in [
    ('R2-N01',pilot_map['P01'][0],pilot_map['P02'][1],'EHT companion publications'),
    ('R2-N02',pilot_map['P03'][0],pilot_map['P04'][1],'LIGO distinct events'),
    ('R2-N03',pilot_map['P05'][0],pilot_map['P07'][1],'NLP summarization'),
    ('R2-N04',next(r['preprint_doi'] for r in entries if r['candidate_id']=='R2-A10'),'10.1371/journal.ppat.1008048','Same-author kinesin articles'),
]:
    add_record(b,'publication',[cid+'-pub'])
    add(cid,a,b,'Purposive contrast',case=block,contrast=block)
    targets.setdefault(b,f"R2-W{len(targets)+1:02}")
assert len(entries)==len(observed)==len({(r['preprint_doi'],r['publication_doi']) for r in entries})
assert not {stem(d) for d in records}&reserved
old_titles={norm(r['title']):r['doi'] for r in prior if r['title']}
baseline=root.parent/'baseline-task2'
with (baseline/'inputs/acl_arxiv.csv').open() as f:
 for r in csv.DictReader(f):
    old_titles[norm(r['title'])]=r['venue_doi'] or r['arxiv_doi'] or r['work_id']
for p in (baseline/'archive/investigator/crossref').glob('*.json'):
 if p.name in ('relation_scan.json','selected.json'):continue
 m=loads(p)['message'];old_titles[norm(one(m.get('title')))]=m['DOI']
def closest(t):
    x=norm(t)
    if not x:return None,0.0
    score,key=max((difflib.SequenceMatcher(None,x,k,autojunk=False).ratio(),k) for k in old_titles)
    return old_titles[key],round(score,4)
pre_work={r['preprint_doi']:targets[r['publication_doi']] for r in entries if not r['contrast_block']}
audit=[]
ev_manifest=[]
for r in entries:
    cid,a,b=r['candidate_id'],r['preprint_doi'],r['publication_doi']
    r.update(preprint_provisional_work=pre_work[a],publication_provisional_work=targets[b])
    matches=[closest(records[d]['title']) for d in (a,b)]
    flag=any(v>=.94 for _,v in matches)
    audit.append(dict(candidate_id=cid,preprint_doi=a,publication_doi=b,
        prior_doi_or_version_stem_collision=False,closest_prior_preprint_title_doi=matches[0][0],
        closest_prior_preprint_title_ratio=matches[0][1],closest_prior_publication_title_doi=matches[1][0],
        closest_prior_publication_title_ratio=matches[1][1],possible_prior_alias=flag,
        identity_screen='Hold for alias review' if flag else 'No prior DOI/version or near-title overlap detected'))
    assert not flag,(cid,matches)
    o=observed[cid]
    links=[x for x in logs if x["id"].startswith(cid+'-') and x["source"] not in {"Crossref","DataCite","Crossref frame"}]
    if cid=='R2-N01':links += [capture['P01-arxiv'],capture['P02-publisher']]
    if cid=='R2-N02':links += [capture['LIGO-publications'],capture['P04-publisher']]
    if cid=='R2-N03':links += [capture['P05-publisher'],capture['P07-publisher']]
    if cid=='R2-N04':links += [capture['R2-A10-repository']]
    if cid in {'P03','P04'}:links.append(capture['LIGO-publications'])
    ev_manifest.append(dict(**o,recorded_utc=obs_time,source_captures=links,
                            assessment="Discovery evidence and reviewer question only"))
flat=[]
for r in entries:
    row={k:" | ".join(v) if isinstance(v,list) else v for k,v in r.items()}
    ev=observed[r['candidate_id']]
    row.update({k:ev[k] for k in ('independent_source','secondary_source','observation')})
    for key in ('preprint','publication'):
        info=records[r[key+'_doi']]
        for k,v in info.items():
            if k not in ('doi','capture'):
                row[key+'_'+k]='; '.join(v) if k=='authors' else json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v
        for k in ('url','retrieved_utc','http_status','snapshot','sha256'):
            row[f'{key}_capture_{k}']=(info['capture'] or {}).get(k)
    flat.append(row)

def save_csv(name,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
save_csv('candidate_manifest.csv',flat)
save_csv('deduplication_audit.csv',audit)
save_csv('hard_negative_manifest.csv',[r for r in flat if r['contrast_block']])
dump('candidate_manifest.json',entries)
dump('records.json',list(records.values()))
dump('independent_evidence.json',ev_manifest)
summary=dict(candidates=len(entries),records=len(records),provisional_work_targets=len(targets),
   potential_positive_work_targets=len({r['publication_doi'] for r in entries if r['lead_class']=='Potential positive'}),
   lead_classes=dict(c.Counter(r['lead_class'] for r in entries)),negative_blocks=len({r['contrast_block'] for r in entries if r['contrast_block']}),
   competing_sequences=len({r['case_id'] for r in entries if r['frame']=='Multi-version claimant extension'}),
   relation_by_class={k:dict(c.Counter(r['candidate_relation'] for r in entries if r['lead_class']==k)) for k in sorted({r['lead_class'] for r in entries})},
   publication_publishers=dict(c.Counter(records[b]['publisher'] or 'Unresolved' for b in targets)),
   publication_venues=dict(c.Counter(records[b]['venue'] or 'Unresolved' for b in targets)),
   preprint_repositories=dict(c.Counter(records[a]['repository'] for a in pre_work)),
   snapshot_http_status=dict(c.Counter(r['http_status'] for r in logs)))
dump('summary.json',summary)
dump("outputs/workbook_data.json",dict(candidates=flat,evidence=ev_manifest,summary=summary))
print(json.dumps(summary,indent=2))
