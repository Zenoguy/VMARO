"""Offline reproduction of Task 10 predeclared projections; requires approved frozen dataset."""
import argparse, csv, hashlib, importlib.util, itertools, json, random, statistics
from collections import Counter, defaultdict
from pathlib import Path
from math import sqrt

ROOT=Path(__file__).resolve().parent
REPLAYS=1000
CAPS=(5,10,20)
MODES=('venue_doi_only','both_dois')
MATCHER_SHA={'original':'c9208aa7aa8f0d51d11278e724751b80fdff7fa4b790a0c47053e7fe22ccd273','revised':'ee8af17ce650e825a813cd7081e4b47252a9885311499ecbd7ea215fc14943cf'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rows):
    if not rows:return
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def pair(a,b):return tuple(sorted((a,b)))
def pairs(groups):
    return {pair(a,b) for g in groups for a,b in itertools.combinations(g,2)}
def metrics(pred,gold,scope):
    p=pred&scope;g=gold&scope
    tp=len(p&g);fp=len(p-g);fn=len(g-p)
    return dict(tp=tp,fp=fp,fn=fn,tn=len(scope-g-p),precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)
def wilson(k,n):
    if not n:return (None,None)
    z=1.95996398454;p=k/n;den=1+z*z/n
    m=(p+z*z/(2*n))/den;d=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,m-d),min(1,m+d)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=ROOT);args=ap.parse_args();root=args.root
    approval=json.loads((root/'approval.json').read_text())
    assert approval['status']=='APPROVED' and approval['expanded_sha256']==sha(root/'expanded.csv') and approval['original_sha256']==sha(root/'original.csv')
    for k,v in MATCHER_SHA.items():assert sha(root/f'{k}_matcher.py')==v
    revised=load('pinned_revised',root/'revised_matcher.py').MultiAPIFetcher()
    original=load('pinned_original',root/'original_matcher.py').MultiAPIFetcher()
    hist=load('pinned_historical_evaluation',root/'historical_evaluate.py')
    def groups(native,rows):
        result=native._deduplicate(rows)
        return [[r['id'],*[d['id'] for d in r.get('duplicate_records',[])]] for r in result]
    def adapt(rows,mode):
        return [dict(id=r['record_id'],record_id=r['record_id'],work_id=r['work_id'],title=r['title'],authors=[r['first_author']] if r['first_author'] else [],first_author=r['first_author'],doi=r['venue_doi'] or (r['arxiv_doi'] if mode=='both_dois' else ''),source='CrossRef' if r['source']=='ACL Anthology' else 'arXiv',url=r['url']) for r in rows]
    methods={'Revised VMARO':lambda rs:revised._deduplicate(rs),'Historical VMARO':lambda rs:original._deduplicate(rs),'DOI only':lambda rs:hist.first_by(rs,lambda r:hist.canonical_doi(r['doi'])),'Title only':lambda rs:hist.first_by(rs,lambda r:hist.normalized_title(r['title'])),'DOI + title/author':hist.guarded,'Raw intake':lambda rs:rs}
    old=read(root/'original.csv');new=read(root/'expanded.csv')
    pools={'original':old,'expanded':new,'combined':old+new}
    for v in sorted({r['volume'] for r in new}):pools[v]=[r for r in new if r['volume']==v]
    perf=[];case=[];trials=[];stability=[];scope_counts=[];group_rows=[]
    for scope,records in pools.items():
        ids={r['record_id']:r for r in records};workids={r['work_id'] for r in records}
        assert len(ids)==len(records)
        universe={pair(a,b) for a,b in itertools.combinations(ids,2)}
        cross={pair(a,b) for a,b in universe if ids[a]['source']!=ids[b]['source']}
        gold={pair(a,b) for a,b in universe if ids[a]['work_id']==ids[b]['work_id']}
        scope_counts.append(dict(scope=scope,records=len(ids),works=len(workids),positives=len(gold),cross_source_pairs=len(cross),negatives=len(cross-gold)))
        byid={r['record_id']:r for r in records}
        for mode in MODES:
            rs=adapt(records,mode); lookup={r['id']:r for r in rs}
            pooled=groups(revised,rs)
            pooled_pred=pairs(pooled)
            for i,g in enumerate(pooled):
                for id_ in g:group_rows.append(dict(scope=scope,mode=mode,group_id=i+1,record_id=id_,primary=id_==g[0],work_id=byid[id_]['work_id']))
            all_direct={}
            for method,rule in methods.items():
                direct={p for p in universe if len(rule([lookup[p[0]],lookup[p[1]]]))==1}
                all_direct[method]=direct
                m=metrics(direct,gold,cross);lo,hi=wilson(m['tp'],len(gold))
                kept=rule(rs)
                perf.append(dict(scope=scope,mode=mode,method=method,protocol='direct',**m,recall_low=lo,recall_high=hi,within_source_fp=len(direct-cross-gold),output_groups=len(kept)))
            m=metrics(pooled_pred,gold,cross);lo,hi=wilson(m['tp'],len(gold))
            perf.append(dict(scope=scope,mode=mode,method='Revised VMARO',protocol='pooled',**m,recall_low=lo,recall_high=hi,within_source_fp=len(pooled_pred-cross-gold),output_groups=len(pooled)))
            for p in sorted(universe):
                case.append(dict(scope=scope,mode=mode,left=p[0],right=p[1],cross_source=int(p in cross),same_work=int(p in gold),revised_pooled=int(p in pooled_pred),**{m:int(p in pred) for m,pred in all_direct.items()}))
            rng=random.Random(20261116)
            for trial in range(REPLAYS):
                ordered=rs.copy();rng.shuffle(ordered)
                for method,rule in methods.items():
                    selected=rule(ordered)
                    for cap in CAPS:
                        top=selected[:cap];distinct=len({r['work_id'] for r in top})
                        trials.append(dict(scope=scope,mode=mode,method=method,trial=trial,cap=cap,selected=len(top),distinct=distinct,redundant=len(top)-distinct,underfilled=int(len(top)<cap)))
            rng=random.Random(12345);patterns=Counter()
            for i in range(REPLAYS):
                ordered=rs.copy();rng.shuffle(ordered);patterns[frozenset(pairs(groups(revised,ordered)))]+=1
            stability.append(dict(scope=scope,mode=mode,distinct_patterns=len(patterns),pair_counts='|'.join(map(str,sorted({len(p) for p in patterns}))),most_frequent=max(patterns.values())))
            print(scope,mode,flush=True)
    summary=[];grouped=defaultdict(list)
    for r in trials:grouped[(r['scope'],r['mode'],r['method'],r['cap'])].append(r)
    for (scope,mode,method,cap),rr in grouped.items():
        vals=[r['distinct'] for r in rr]
        summary.append(dict(scope=scope,mode=mode,method=method,cap=cap,mean_distinct=statistics.mean(vals),min_distinct=min(vals),max_distinct=max(vals),runs_redundancy=sum(r['redundant']>0 for r in rr),runs_underfilled=sum(r['underfilled'] for r in rr),mean_redundant=statistics.mean(r['redundant'] for r in rr)))
    paired=[]
    for scope in pools:
        for method in methods:
            for cap in CAPS:
                a=grouped[(scope,MODES[0],method,cap)];b=grouped[(scope,MODES[1],method,cap)]
                delta=[x['distinct']-y['distinct'] for x,y in zip(a,b)];s=sorted(delta)
                paired.append(dict(scope=scope,method=method,cap=cap,mean_delta=statistics.mean(delta),min_delta=min(delta),max_delta=max(delta),permutation_q025=s[24],permutation_q975=s[974],proportion_positive=sum(x>0 for x in delta)/len(delta)))
    for name,rows in [('scope_counts',scope_counts),('pair_metrics',perf),('pair_predictions',case),('group_assignments',group_rows),('cap_trials',trials),('cap_summary',summary),('paired_intake',paired),('order_stability',stability)]:write(root/f'{name}.csv',rows)
if __name__=='__main__':main()
