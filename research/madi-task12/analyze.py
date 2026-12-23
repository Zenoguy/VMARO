"""Reconcile archived MaDI outputs without running or modifying a matcher."""
import csv, json, hashlib, re
from collections import Counter, defaultdict
from pathlib import Path
R=Path(__file__).resolve().parent; S=R/'sources'
def read(p,delimiter=','):
    with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f,delimiter=delimiter))
def pairs(p):
    with p.open(newline='') as f:
        rows=[tuple(sorted(r)) for r in csv.reader(f,delimiter='\t')]
    assert len(rows)==len(set(rows)) and all(len(r)==2 and r[0]!=r[1] for r in rows)
    return set(rows)
def write(n,rows):
    with (R/n).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def key(r):return tuple(sorted((r['left_id'],r['right_id'])))
def hash_(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=read(S/'audit.csv');assert hash_(S/'audit.csv')==hash_(S/'repository_audit.csv')=='4fd4143c0bc70ba2bece0461db3cd9f0b9f3b58ba47bb9acff2c5dc3822abb5a'
categories=['metadata supports match','suspected nonduplicate','unresolved','publisher-confirmed false merge']
assert len(a)==len({r['id'] for r in a})==142
assert Counter(r['assessment'] for r in a)==dict(zip(categories,[40,49,50,3]))
arch=json.loads((S/'madi_audit_pairwise_check.json').read_text())
assert arch['assessments']==dict(Counter(r['assessment'] for r in a))
assert sum(r['n'] for r in arch['breakdown'])==142 and all(not r['production_pair_match'] for r in arch['breakdown'])
assert {r['assessment']:r['n'] for r in arch['breakdown']}==dict(Counter(r['assessment'] for r in a))
assert {r['id'] for r in arch['confirmed_cases']}=={'C47','O46','O47'}
sample={r['audit_id']:r for r in read(S/'adjudicated-sample.tsv','\t')}
assert len(sample)==6 and Counter(r['prior_label'] for r in sample.values())=={categories[0]:3,categories[2]:3}
assert all(r['assessment'].startswith('same work supported') for r in sample.values())
method_names=['current','direct','hard-veto','affirmative','part']
metrics=[];audit_summary=[];reconciled=[];transitions=[];known_false=[]; bounds=[]
for src,prefix,label in [('crossref','C','crossref'),('open_alex','O','openalex')]:
    goldrows=read(S/f'dblp_{label}_test.csv')
    gold={tuple(sorted((r['id_dblp'],r['id_'+label]))):int(r['label']) for r in goldrows}
    assert len(gold)==len(goldrows)==6666 and Counter(gold.values())=={0:5000,1:1666}
    sets={m:pairs(S/f'{src}-{m}-pairs.tsv') for m in method_names}
    audit=[r for r in a if r['id'].startswith(prefix)]
    bykey={key(r):r for r in audit}
    assert len(bykey)==len(audit)
    assert set(bykey)==sets['affirmative']-sets['current']-gold.keys()
    false={key(r) for r in audit if r['assessment']==categories[3]}
    assert sets['affirmative']-sets['part']==false and not sets['part']-sets['affirmative']
    audit_summary.append(dict(scope=src,**{k:sum(r['assessment']==k for r in audit) for k in categories},total=len(audit)))
    for r in audit:
        assert key(r) not in gold
        if r['id'] in sample:assert r['assessment']==sample[r['id']]['prior_label']
        parts=lambda t:set(re.findall(r'\bpart\s+(\d+)\b',t,re.I))
        l,h=parts(r['left_title']),parts(r['right_title']);veto=bool(l and h and l.isdisjoint(h))
        assert veto==(key(r) in false)
        reconciled.append(dict(dataset=src,**r,original_label_status='outside supplied labels',in_current=key(r) in sets['current'],in_hard_veto=key(r) in sets['hard-veto'],in_affirmative=True,in_numbered_part=key(r) in sets['part'],production_pair_match=False,numbered_part_conflict=veto,supplementary_evidence=sample.get(r['id'],{}).get('assessment',''),supplementary_source=sample.get(r['id'],{}).get('source','')))
        if veto:known_false.append(dict(dataset=src,audit_id=r['id'],left_id=r['left_id'],right_id=r['right_id'],left_title=r['left_title'],right_title=r['right_title'],left_doi='10.1016/j.jcp.2019.02.048',right_doi='10.1016/j.jcp.2019.02.049',disposition='removed by numbered-part veto'))
    for m,pred in sets.items():
        tp=sum(gold[k]==1 for k in pred&gold.keys());fp=sum(gold[k]==0 for k in pred&gold.keys());fn=1666-tp
        u=pred-gold.keys();f=len(u&false);support=sum(key(r) in u and r['id'] in sample for r in audit)
        metadata=sum(key(r) in u and (r['assessment']==categories[0] or r['id'] in sample) for r in audit)
        metrics.append(dict(scope=src,method=m,tp=tp,fp=fp,fn=fn,tn=5000-fp,labelled_precision=tp/(tp+fp),labelled_recall=tp/1666,labelled_f1=2*tp/(2*tp+fp+fn),unlabelled=len(u),predictions=len(pred),known_false_outside=f,external_support_outside=support,metadata_or_external_support_outside=metadata))
    for before,after in [('current','hard-veto'),('hard-veto','affirmative'),('affirmative','part')]:
        left,right=sets[before],sets[after];delta={}
        for direction,ps in [('removed',left-right),('added',right-left)]:
            for kind,condition in [('labelled_positive',lambda k:gold.get(k)==1),('labelled_negative',lambda k:gold.get(k)==0),('unlabelled',lambda k:k not in gold)]:
                delta[direction+'_'+kind]=sum(condition(k) for k in ps)
        transitions.append(dict(scope=src,before=before,after=after,**delta))
for m in method_names:
    rows=[r for r in metrics if r['method']==m]; fields=['tp','fp','fn','tn','unlabelled','predictions','known_false_outside','external_support_outside','metadata_or_external_support_outside']
    d={k:sum(r[k] for r in rows) for k in fields};tp,fp,fn=d['tp'],d['fp'],d['fn']
    metrics.append(dict(scope='pooled_replay_instances',method=m,tp=tp,fp=fp,fn=fn,tn=d['tn'],labelled_precision=tp/(tp+fp),labelled_recall=tp/(tp+fn),labelled_f1=2*tp/(2*tp+fp+fn),**{k:d[k] for k in fields[4:]}))
for r in metrics:
    n=r['predictions'];tp=r['tp'];u=r['unlabelled'];f=r['known_false_outside']
    bounds.append(dict(scope=r['scope'],method=r['method'],predictions=n,known_labelled_true=tp,known_labelled_false=r['fp'],outside_labels=u,confirmed_false_outside=f,strict_lower=tp/n,strict_upper=(tp+u-f)/n,conditional_external_lower=(tp+r['external_support_outside'])/n,conditional_metadata_external_lower=(tp+r['metadata_or_external_support_outside'])/n))
audit_summary.append(dict(scope='pooled_replay_instances',**dict(zip(categories,[40,49,50,3])),total=142))
repeat=defaultdict(list)
for r in a:repeat[key(r)].append(r)
assert len(repeat)==139 and all(len({r['assessment'] for r in rr})==1 for rr in repeat.values())
assert len([v for v in repeat.values() if len(v)>1])==3
audit_summary.append(dict(scope='unique_endpoint_pairs_descriptive',**{k:sum(rr[0]['assessment']==k for rr in repeat.values()) for k in categories},total=len(repeat)))
# Strict: metadata/support remain uncertain; conditional: explicitly assume support is true.
audit_bounds=[]
for label,n,f,ext,meta in [('all_142_replay_instances',142,3,6,43),('retained_139_after_veto',139,0,6,43),('unique_endpoint_pairs',139,2,6,43)]:
    for scenario,minimum in [('strict_confirmed_false_only',0),('conditional_six_external_support_true',ext),('conditional_metadata_or_external_support_true',meta)]:
        audit_bounds.append(dict(scope=label,scenario=scenario,denominator=n,minimum_true=minimum,maximum_true=n-f,precision_lower=minimum/n,precision_upper=(n-f)/n))
for n,rows in [('labelled_metrics.csv',metrics),('audit_distribution.csv',audit_summary),('audit_reconciled.csv',reconciled),('method_transitions.csv',transitions),('numbered_part_cases.csv',known_false),('prediction_precision_bounds.csv',bounds),('audit_precision_bounds.csv',audit_bounds),('repeated_pair_ids.csv',[dict(left_id=k[0],right_id=k[1],audit_ids='|'.join(r['id'] for r in rr),assessment=rr[0]['assessment']) for k,rr in repeat.items() if len(rr)>1])]:write(n,rows)
assert len(known_false)==3
recall=[]
for x in (0,6,43,139):
    for method,t in [('current',2085),('affirmative',2762),('part',2762)]:
        added=0 if method=='current' else x
        recall.append(dict(method=method,assumed_true_audit_instances=x,restricted_positive_denominator=3332+x,restricted_recovered=t+added,restricted_recall=(t+added)/(3332+x)))
write('restricted_recall_sensitivity.csv',recall)
(R/'verification.json').write_text(json.dumps(dict(audit_sha256=hash_(S/'audit.csv'),audit_rows=142,unique_endpoint_pairs=139,source_qualified_pairs=142,archived_audit_match=True,export_added_unlabelled_match=True,all_audit_links_outside_supplied_labels=True,numbered_part_exact_removed_set=True,external_support_rows=6,source_sha256={p.name:hash_(p) for p in sorted(S.iterdir()) if p.is_file()}),indent=2))
print('PASS: all 142 source-qualified audit links reconcile; 139 unique endpoint pairs.')
