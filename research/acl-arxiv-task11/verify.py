"""Validate the final numerical result structure and approval gate."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent
def rows(n):return list(csv.DictReader((p/n).open()))
def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
approval=json.loads((p/'approval.json').read_text())
assert approval['status']=='APPROVED'
assert approval['expanded_sha256']==sha('expanded.csv')
assert approval['original_sha256']==sha('original.csv')
assert approval['ledger_sha256']==sha('adjudication_ledger.csv')
assert sha('original_frozen_input.csv')=='01debb276bd571ccb3f74cc4bac949bff8f3233051f1d55b2e6f88c91f845f21'
assert sha('original_matcher.py')=='c9208aa7aa8f0d51d11278e724751b80fdff7fa4b790a0c47053e7fe22ccd273'
assert sha('revised_matcher.py')=='ee8af17ce650e825a813cd7081e4b47252a9885311499ecbd7ea215fc14943cf'
ledger=rows('adjudication_ledger.csv')
assert Counter(r['decision'] for r in ledger)=={'Same work':25,'Singleton in intake':11,'Hold':12}
expanded=rows('expanded.csv');original=rows('original.csv')
assert not {r['work_id'] for r in expanded}&{r['work_id'] for r in original}
assert len({r['record_id'] for r in expanded+original})==111
assert {r['work_id'] for r in expanded}=={r['work_id'] for r in ledger if r['decision']!='Hold'}
assert not any('acl:'+r['acl_id'] in {x['record_id'] for x in expanded} for r in ledger if r['decision']=='Hold')
cap=rows('cap_trials.csv');perf=rows('pair_metrics.csv');pairs=rows('pair_predictions.csv');scope=rows('scope_counts.csv');group=rows('group_assignments.csv');st=rows('order_stability.csv')
assert len(cap)==216000 and len(perf)==84
assert len(pairs)==sum(int(x['records'])*(int(x['records'])-1) for x in scope)
assert len(group)==2*sum(int(x['records']) for x in scope)
assert all(x['within_source_fp']=='0' and x['fp']=='0' for x in perf if x['method']=='Revised VMARO')
assert all(x['distinct_patterns']=='1' for x in st)
assert set(Counter((x['scope'],x['mode'],x['method'],x['cap']) for x in cap).values())=={1000}
assert all(int(x['selected'])-int(x['distinct'])==int(x['redundant']) for x in cap)
assert all(int(x['underfilled'])==int(int(x['selected'])<int(x['cap'])) for x in cap)
d={'status':'PASS','pair_metrics_rows':len(perf),'pair_predictions_rows':len(pairs),'group_assignments_rows':len(group),'cap_trials_rows':len(cap),'order_stability_replays':12000,'archived_baseline_checks':len(rows('baseline_reproduction_checks.csv')),'revised_false_positives':0,'revised_order_pattern_counts':[int(x['distinct_patterns']) for x in st],'complete_scope_modes':[x['scope'] for x in scope]}
(p/'verification.json').write_text(json.dumps(d,indent=2));print(d)
