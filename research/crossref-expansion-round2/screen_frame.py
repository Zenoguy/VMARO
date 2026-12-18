from capture import ROOT,PREFIXES,PILOT
import csv,collections,hashlib,json,re,unicodedata
from pathlib import Path
B=ROOT.parent
V=B/'crossref-expansion-v1'
def read(p):return json.loads(p.read_text())
def doi(x):return re.sub(r'^https?://(?:dx\.)?doi\.org/','',str(x).strip().lower())
def stem(x):return re.sub(r'(?:[/._-]v\d+|(?<=\d)v\d+)$','',doi(x))
def title(x):
 if isinstance(x,list):x=x[0] if x else ''
 return ''.join(c for c in unicodedata.normalize('NFKC',x or '').casefold() if c.isalnum())
def get_title(m):return next(iter(m.get('title') or []),'')
old=read(V/'records.json')
reserved={stem(r['doi']) for r in old}
old_titles={title(r['title']) for r in old if r['title']}
archive=B/'baseline-task2/archive/investigator/crossref'
for p in archive.glob('*.json'):
 if p.name in ('selected.json','relation_scan.json'):continue
 m=read(p)['message']; reserved.add(stem(m['DOI'])); old_titles.add(title(get_title(m)))
for r in csv.DictReader((B/'baseline-task2/inputs/acl_arxiv.csv').open()):
 reserved.update(stem(r[k]) for k in ('venue_doi','arxiv_doi') if r[k]); old_titles.add(title(r['title']))
old_pub_prefix={doi(r['publication_doi']).split('/')[0] for r in csv.DictReader((B/'crossref-round2-preflight/verified_v1_adjudications.csv').open()) if r['reporting_scope']=='same_work'}
prior=read(archive/'relation_scan.json')['message']['items']
strata=collections.defaultdict(list)
log=[]
frames={}
for s,prefix in PREFIXES.items():
 snap=ROOT/'snapshots'/f'frame-{s}-projection-updated.json'
 try:items=read(snap)['message']['items']; chosen_frame=str(snap.relative_to(ROOT))
 except (ValueError,KeyError,TypeError,FileNotFoundError):
  items=[m for m in prior if doi(m['DOI']).startswith(prefix+'/')]; chosen_frame='Round 1 archived Crossref scan fallback'
 frames[s]=dict(source=chosen_frame,rows=len(items))
 for m in items:
  pre=doi(m['DOI']); pretitle=get_title(m); t=title(pretitle)
  for rel in m.get('relation',{}).get('is-preprint-of',[]):
   if rel.get('id-type')!='doi':continue
   pub=doi(rel['id']); group=s
   if s=='rxiv' and chosen_frame.startswith('snapshots/'):
    host=str(m.get('group-title','')).lower()
    group='medrxiv' if 'medrxiv' in host else 'biorxiv' if 'biorxiv' in host else s
   reason=None
   if not (pre.startswith('10.') and pub.startswith('10.') and '/' in pub) or pre==pub:reason='invalid or identical identifier'
   elif stem(pre) in reserved or stem(pub) in reserved:reason='reserved Round 1/baseline DOI or version stem'
   elif t in old_titles:reason='normalized title overlap with Round 1/baseline'
   elif not t or re.search(r'(?i)^\s*(?:removed|withdrawn|data from|supplementary|appendix|figures?\s+from)\b',pretitle):reason='ineligible or insufficient manuscript title'
   if reason:log.append(dict(pre=pre,pub=pub,stratum=group,reason=reason));continue
   h=hashlib.sha256(f'vmaro-crossref-r2-121|{pre}|{pub}'.encode()).hexdigest()
   strata[group].append(dict(pre=pre,pub=pub,stratum=group,frame=chosen_frame,order_hash=h,pre_index=m))
used=set();seen_titles=set();selected=[]
for group,rows in sorted(strata.items()):
 chosen=[];prefixes=set()
 ranked=sorted(rows,key=lambda r:(r['pub'].split('/')[0] in old_pub_prefix,r['order_hash']))
 for cap in (True,False):
  for row in ranked:
   if len(chosen)>=3:break
   keys={stem(row[k]) for k in ('pub','pre')}; nt=title(get_title(row['pre_index']))
   pub_prefix=row['pub'].split('/')[0]
   if used&keys or nt in seen_titles or (cap and pub_prefix in prefixes):continue
   used.update(keys);seen_titles.add(nt);prefixes.add(pub_prefix)
   row.update(candidate_id=f'R2-A{len(selected)+1:02}',publisher_prefix_cap_fallback=not cap)
   chosen.append(row);selected.append(row)
 for r in rows:
  if r not in chosen:log.append(dict(pre=r['pre'],pub=r['pub'],stratum=group,reason='outside quota or repeat work/sequence proxy'))
log.append(dict(pre='10.48550/arxiv.1912.08777',pub='10.18653/v1/2020.emnlp-main.372',stratum='pilot',reason='Crossref DOI belongs to a different article; PMLR PEGASUS page has no verified Crossref publication DOI'))
(ROOT/'selection.json').write_text(json.dumps(dict(frames=frames,selected=selected,rejected=log,reserved_version_stems=sorted(reserved)),indent=2)+'\n')
for r in selected: print(r['candidate_id'],r['stratum'],r['pre'],r['pub'],get_title(r['pre_index'])[:110])
