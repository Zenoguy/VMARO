import collections as c,csv,json,pathlib
root=pathlib.Path(__file__).resolve().parent
v1=root.parent/'crossref-expansion-v1'
p=root.parent/'crossref-round2-preflight'
records={r['doi']:r for r in json.loads((v1/'records.json').read_text())}
discipline=dict(A07='Reproductive biology',A14='Digital health',A06='Plant genomics',A08='Environmental toxicology',A09='Environmental public health',A11='Wireless engineering',A12='Control engineering',A30='Nursing / social health',A32='Gender studies / humanities')
rows=[]
with (p/'verified_v1_adjudications.csv').open() as stream:
 for a in csv.DictReader(stream):
  pre,pub=[records[a[k]] for k in ('preprint_doi','publication_doi')]
  candidate=next(r for r in json.loads((v1/'candidate_manifest.json').read_text()) if r['candidate_id']==a['candidate_id'])
  snap=pub['capture']; m=json.loads((v1/snap['snapshot']).read_text()).get('message',{}) if snap['http_status']=='200' else {}
  a.update(publisher=m.get('publisher'),venue=pub['venue'],venue_type=m.get('type'),year=(pub['date'] or '')[:4],
           repository=('Research Square' if pre['doi'].startswith('10.21203/') else 'Preprints.org' if pre['doi'].startswith('10.20944/') else 'medRxiv' if pre['doi'].startswith('10.1101/2020.04') else 'TMU repository' if pre['doi'].startswith('10.32920/') else 'ADA Figshare'),
           discipline=discipline.get(candidate['case_id']),relation=candidate['metadata_status'],
           completeness='Incomplete' if candidate['incomplete_fields'] else 'Captured core fields present',
           work_group=a['publication_doi'] if a['reporting_scope']=='same_work' else None)
  rows.append(a)
pos=[r for r in rows if r['work_group']]
works=list({r['work_group']:r for r in pos}.values())
metrics=['publisher','venue','venue_type','year','repository','discipline','relation','completeness']
summary=dict(total=len(rows),labels=dict(c.Counter(x['reporting_scope'] for x in rows)),positive_pairs=len(pos),positive_work_groups=len(works),
             positive_pairs_breakdown={k:dict(c.Counter(x[k] for x in pos)) for k in metrics},
             positive_work_breakdown={k:dict(c.Counter(x[k] for x in works)) for k in metrics},
             prior_discovery_records=len(records),unresolved=[r['candidate_id'] for r in rows if r['reporting_scope']=='excluded_unresolved'])
(root/'round1_diversity.json').write_text(json.dumps(summary,indent=2)+'\n')
with (root/'round1_diversity.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(summary,indent=2))
