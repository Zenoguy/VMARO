"""Create the adjudicated research-only manifest from the approved recommendations."""
import csv,json,hashlib,re,unicodedata,zipfile,io
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
from difflib import SequenceMatcher
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,rs):
    with (ROOT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rs[0]);w.writeheader();w.writerows(rs)
def norm(x):return ''.join(c for c in unicodedata.normalize('NFKC',x).casefold() if c.isalnum())
def stem(x):return re.sub(r'(?:[/._-]v\d+|(?<=\d)v\d+)$','',x.strip().lower())
def main():
    # Approval is supplied as a separately recorded author decision, not inferred from recommendations.
    approval=json.loads((ROOT/'author_approval_record.json').read_text())
    assert approval['status']=='APPROVED'
    rec=read(ROOT/'recommendations.csv')
    reconcile=json.loads((ROOT/'reconciliation.json').read_text())
    assert sha(ROOT/'recommendations.csv')==reconcile['recommendations_sha256']==approval['recommendations_sha256']
    with zipfile.ZipFile(ROOT/'task10_evidence_bundle.zip') as z:
        raw=z.read('candidate_inventory.csv')
        assert hashlib.sha256(raw).hexdigest()==reconcile['inventory_sha256']
        inventory={r['candidate_id']:r for r in csv.DictReader(io.StringIO(raw.decode()))}
        assert len(inventory)==len(rec)==len({r['candidate_id'] for r in rec})==48
        for r in rec:assert all(r[k]==v for k,v in inventory[r['candidate_id']].items())
    decision=Counter(r['ai_recommended_decision'] for r in rec)
    assert decision=={'Same work':25,'Singleton in intake':11,'Hold':12}
    reviewed={
      '2024.naacl-long.317':('Same work','Workshop and conference versions have matching authors and abstracts.'),
      '2024.naacl-long.393':('Same work','Both records describe the same Elastic Weight Removal method.'),
      '2024.naacl-long.132':('Same work','Matching authors and distinctive medical-assistant memory architecture.'),
      '2024.emnlp-main.165':('Hold','Additional arXiv record has overlapping authors and methodology; version-chain identity needs clarification.')
    }
    new=[];ledger=[]
    for r in rec:
        label=r['ai_recommended_decision'];work=r['ai_recommended_work_id']
        individual=reviewed.get(r['acl_id'])
        if individual:assert label==individual[0]
        ledger.append(dict(candidate_id=r['candidate_id'],acl_id=r['acl_id'],decision=label,work_id=work if label!='Hold' else '',decision_basis='Author explicitly reviewed this case' if individual else 'AI recommendation approved as part of complete author-approved collection',author_case_rationale=individual[1] if individual else '',ai_rationale=r['ai_rationale'],approval_record='author_approval_record.json'))
        if label=='Hold':continue
        assert work and r['acl_doi'] and r['acl_title'] and r['acl_authors'] and float(r['prior_similarity'])<94
        new.append(dict(record_id='acl:'+r['acl_id'],work_id=work,source='ACL Anthology',title=r['acl_title'],first_author=r['acl_authors'].split(';')[0].strip(),year=r['acl_date'][:4],url=r['acl_url'],venue_doi=r['acl_doi'],arxiv_doi='',source_note='Approved '+label,volume=r['volume']))
        if label=='Same work':
            assert r['arxiv_id'] and r['arxiv_doi'] and r['arxiv_title'] and r['arxiv_authors']
            assert r['crossref_relations']=='{}' and r['datacite_relations']=='[]'
            new.append(dict(record_id='arxiv:'+r['arxiv_id'],work_id=work,source='arXiv',title=r['arxiv_title'],first_author=r['arxiv_authors'].split(';')[0].strip(),year=r['arxiv_date'][:4],url=r['arxiv_url'],venue_doi='',arxiv_doi=r['arxiv_doi'],source_note=r['arxiv_publication_note'],volume=r['volume']))
    assert sha(ROOT/'original_frozen_input.csv')=='01debb276bd571ccb3f74cc4bac949bff8f3233051f1d55b2e6f88c91f845f21'
    old=read(ROOT/'original_frozen_input.csv')
    for r in old:r['volume']='2025.naacl-long'
    assert len(old)==50 and len(new)==61
    oldwork={r['work_id'] for r in old};newwork={r['work_id'] for r in new}
    assert len(oldwork)==26 and len(newwork)==36 and not oldwork&newwork
    assert len({r['record_id'] for r in old+new})==111
    assert len({stem(r['venue_doi'] or r['arxiv_doi']) for r in old+new})==111
    # Verify cross-work alias candidates by checking similarities across all different work IDs.
    different=[]
    for i,a in enumerate(old+new):
        for b in (old+new)[i+1:]:
            if a['work_id']==b['work_id']:continue
            score=SequenceMatcher(None,norm(a['title']),norm(b['title']),autojunk=False).ratio()
            different.append(dict(left=a['record_id'],right=b['record_id'],left_work=a['work_id'],right_work=b['work_id'],cross_cohort=int((a in old)!=(b in old)),title_similarity=round(score,6)))
    different.sort(key=lambda r:r['title_similarity'],reverse=True)
    assert different[0]['title_similarity']<.94
    write('disjointness_screen.csv',different);write('expanded.csv',new);write('original.csv',old);write('adjudication_ledger.csv',ledger)
    (ROOT/'approval.json').write_text(json.dumps(dict(status='APPROVED',author_approval_record='author_approval_record.json',expanded_sha256=sha(ROOT/'expanded.csv'),original_sha256=sha(ROOT/'original.csv'),ledger_sha256=sha(ROOT/'adjudication_ledger.csv'),excluded_candidates=12,expanded_works=36,expanded_records=61,original_works=26,original_records=50,combined_works=62,combined_records=111,highest_cross_work_title_screen=different[0]),indent=2))
    print('Frozen',len(new),len(newwork),len(old),len(oldwork),different[0])
if __name__=='__main__':main()
