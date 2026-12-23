"""Publication outputs, work-level paired recall uncertainty and trial-level diagnostics."""
import csv,json,random,statistics,platform,sys
from pathlib import Path
from collections import defaultdict
from math import comb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from matplotlib import rcParams
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.pagesizes import A4

ROOT=Path(__file__).resolve().parent
def read(n):
    with (ROOT/n).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def write(n,rows):
    with (ROOT/n).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def pct(x):return '—' if x=='' else f'{float(x)*100:.1f}%'
def val(x):return f'{float(x):.3f}'
def nice(s):return {'original':'Original (NAACL 2025)','expanded':'Expanded','combined':'Combined','2023.acl-long':'ACL 2023','2024.emnlp-main':'EMNLP 2024','2024.naacl-long':'NAACL 2024'}[s]
def mode_label(s):return 'Missing arXiv DOI' if s=='venue_doi_only' else 'Distinct unlinked DOIs'
def save(fig,name):
    for ext in ('pdf','svg','png'):
        fig.savefig(ROOT/f'{name}.{ext}',bbox_inches='tight',dpi=200)
    plt.close(fig)
def main():
    perf=read('pair_metrics.csv'); counts=read('scope_counts.csv'); caps=read('cap_summary.csv'); paired=read('paired_intake.csv'); stability=read('order_stability.csv')
    predictions=read('pair_predictions.csv')
    modes=('venue_doi_only','both_dois'); scopes=('original','expanded','combined','2023.acl-long','2024.emnlp-main','2024.naacl-long')
    pm={(r['scope'],r['mode'],r['method'],r['protocol']):r for r in perf}
    cm={(r['scope'],r['mode'],r['method'],int(r['cap'])):r for r in caps}
    ps={(r['scope'],r['method'],int(r['cap'])):r for r in paired}
    cs={r['scope']:r for r in counts}
    revised=lambda s,m:pm[s,m,'Revised VMARO','pooled']
    old_archive=json.loads((ROOT/'original_archived_results.json').read_text())
    baseline_checks=[]
    for m in modes:
        archived=old_archive['modes'][m]
        fresh=revised('original',m)
        for k in ('tp','fp','fn'):
            expected=archived['pairwise'][k];actual=int(fresh[k]);assert actual==expected;baseline_checks.append(dict(mode=m,metric=k,archived=expected,fresh=actual))
        assert int(fresh['output_groups'])==archived['result_groups']
        assert int(pm['original',m,'Revised VMARO','direct']['tp'])==archived['pair_direct']
        for cap in (5,10,20):
            got=cm['original',m,'Revised VMARO',cap];want=archived['cap'][str(cap)]
            assert abs(float(got['mean_distinct'])-want['mean_distinct'])<1e-12
            assert int(got['runs_redundancy'])==want['runs_with_redundancy']
            baseline_checks.append(dict(mode=m,metric=f'cap {cap} mean distinct',archived=want['mean_distinct'],fresh=got['mean_distinct']))
    write('baseline_reproduction_checks.csv',baseline_checks)
    # One positive pair per work. Preserve paired outcomes across DOI modes and stratify by venue.
    record_index={r['record_id']:r for name in ('original.csv','expanded.csv') for r in read(name)}
    positive=defaultdict(dict)
    for r in predictions:
        if r['cross_source']=='1' and r['same_work']=='1':
            positive[(r['scope'],r['left'],r['right'])][r['mode']]=r
    uncertainty=[]
    for s in scopes:
        strata=defaultdict(list)
        for (scope,l,r),outcomes in positive.items():
            if scope!=s:continue
            a,b=(int(outcomes[m]['Revised VMARO']) for m in modes)
            strata[record_index[l]['volume']].append((a,b))
        pairs=[p for p in strata.values() for p in p];n=len(pairs)
        assert n==int(cs[s]['positives'])
        deltas=[];rng=random.Random(20261220)
        for _ in range(10000):
            draw=[rng.choice(items) for items in strata.values() for i in range(len(items))]
            deltas.append(sum(a-b for a,b in draw)/n)
        deltas.sort()
        x=sum(a>b for a,b in pairs);y=sum(b>a for a,b in pairs);discord=x+y
        pvalue=min(1,2*sum(comb(discord,k) for k in range(min(x,y)+1))/(2**discord)) if discord else 1
        uncertainty.append(dict(scope=s,positive_works=n,missing_only_success=x,distinct_only_success=y,paired_recall_difference=sum(a-b for a,b in pairs)/n,bootstrap_low=deltas[249],bootstrap_high=deltas[9749],exact_paired_sign_p=pvalue))
    write('paired_work_uncertainty.csv',uncertainty)
    # Audit pair and trial counts, group memberships and scope consistency.
    assert len(predictions)==sum(2*int(r['records'])*(int(r['records'])-1)//2 for r in counts)
    for r in perf:
        c=cs[r['scope']];assert sum(int(r[k]) for k in ('tp','fp','fn','tn'))==int(c['cross_source_pairs'])
        assert int(r['tp'])+int(r['fn'])==int(c['positives'])
    for r in stability:assert int(r['distinct_patterns'])>=1
    # Publication-ready figures with editable vector versions.
    rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','figure.dpi':150})
    palette=['#176B87','#CA7238']
    fig,ax=plt.subplots(figsize=(7.7,4.2))
    x=list(range(len(scopes)))
    for j,m in enumerate(modes):
        points=[revised(s,m) for s in scopes];values=[float(r['recall'])*100 for r in points]
        lows=[v-float(r['recall_low'])*100 for v,r in zip(values,points)];highs=[float(r['recall_high'])*100-v for v,r in zip(values,points)]
        ax.errorbar([v+(-.10 if j==0 else .10) for v in x],values,yerr=[lows,highs],fmt='o',capsize=4,color=palette[j],label=mode_label(m),markersize=6)
    ax.set_xticks(x,[nice(s).replace(' (NAACL 2025)','')+'\n(n='+cs[s]['positives']+')' for s in scopes]);ax.set_ylabel('Recall of same-work pairs (%)');ax.set_ylim(-5,105);ax.grid(axis='y',alpha=.23);ax.legend(frameon=False,loc='center right');fig.tight_layout();save(fig,'figure1_recall')
    fig,axs=plt.subplots(1,3,figsize=(9,3.4),sharey=False)
    for ax,s in zip(axs,('original','expanded','combined')):
        for j,m in enumerate(modes):
            y=[float(cm[s,m,'Revised VMARO',cap]['mean_distinct']) for cap in (5,10,20)]
            ax.plot((5,10,20),y,marker='o',linewidth=2,color=palette[j],label=mode_label(m))
        ax.plot((5,10,20),(5,10,20),color='#888',linestyle=':',label='Maximum distinct')
        ax.set_title(nice(s).replace(' (NAACL 2025)',''));ax.set_xticks([5,10,20]);ax.set_xlabel('Intake limit');ax.grid(alpha=.18)
    axs[0].set_ylabel('Mean distinct works');handles,labels=axs[0].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,-.02));fig.tight_layout(rect=[0,.12,1,1]);save(fig,'figure2_intake')
    fig,ax=plt.subplots(figsize=(7.6,3.8))
    for j,s in enumerate(('original','expanded','combined')):
        vals=[float(ps[s,'Revised VMARO',cap]['mean_delta']) for cap in (5,10,20)]
        lows=[v-float(ps[s,'Revised VMARO',cap]['permutation_q025']) for v,cap in zip(vals,(5,10,20))]
        highs=[float(ps[s,'Revised VMARO',cap]['permutation_q975'])-v for v,cap in zip(vals,(5,10,20))]
        ax.errorbar([c+(j-1)*.45 for c in (5,10,20)],vals,yerr=[lows,highs],fmt='o',capsize=4,label=nice(s).replace(' (NAACL 2025)',''),color=['#176B87','#7E5E9C','#CA7238'][j])
    ax.axhline(0,color='#888',lw=.8);ax.set_xlabel('Intake limit');ax.set_ylabel('Additional distinct works\n(missing minus distinct DOI)');ax.set_xticks([5,10,20]);ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);fig.tight_layout();save(fig,'figure3_paired_intake')
    # Machine-readable all methods plus focused manuscript tables.
    main_rows=[]
    for s in scopes:
        for m in modes:
            r=revised(s,m);main_rows.append(dict(cohort=nice(s),condition=mode_label(m),records=cs[s]['records'],works=cs[s]['works'],cross_pairs=cs[s]['cross_source_pairs'],positives=cs[s]['positives'],tp=r['tp'],fp=r['fp'],fn=r['fn'],precision=r['precision'],recall=r['recall'],f1=r['f1'],recall_low=r['recall_low'],recall_high=r['recall_high']))
    write('publication_pair_table.csv',main_rows)
    main_caps=[]
    for s in ('original','expanded','combined'):
        for cap in (5,10,20):
            a,b=(cm[s,m,'Revised VMARO',cap] for m in modes);p=ps[s,'Revised VMARO',cap]
            main_caps.append(dict(cohort=nice(s),cap=cap,mean_missing=a['mean_distinct'],mean_distinct_dois=b['mean_distinct'],mean_gain=p['mean_delta'],runs_redundant_missing=a['runs_redundancy'],runs_redundant_distinct=b['runs_redundancy'],permutation_q025=p['permutation_q025'],permutation_q975=p['permutation_q975']))
    write('publication_intake_table.csv',main_caps)
    # Record environment used for this offline reproduction.
    import requests,reportlab
    (ROOT/'environment.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),requests=requests.__version__,matplotlib=matplotlib.__version__,reportlab=reportlab.Version),indent=2))
    print('Validated archived original and generated publication figures, tables and uncertainty')
if __name__=='__main__':main()
