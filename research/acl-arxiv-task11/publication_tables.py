"""Generate standalone LaTeX tabular environments from the final publication CSVs."""
import csv
from pathlib import Path
R=Path(__file__).resolve().parent
def read(n):
    with (R/n).open(newline='') as f:return list(csv.DictReader(f))
def esc(x):
    return str(x).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
def pct(x):
    return '--' if x=='' else f'{float(x)*100:.1f}'+r'\%'
def table(spec,header,rows,caption,label):
    return '\n'.join([r'\begin{table*}[t]',r'\centering',r'\small',r'\begin{tabular}{'+spec+'}',r'\toprule',' & '.join(header)+r' \\',r'\midrule',*(' & '.join(map(str,r))+r' \\' for r in rows),r'\bottomrule',r'\end{tabular}',r'\caption{'+caption+'}',r'\label{'+label+'}',r'\end{table*}',''])
r=read('publication_pair_table.csv')
pr=[(esc(x['cohort']), 'Missing' if x['condition'].startswith('Missing') else 'Distinct',x['positives'],x['tp'],x['fp'],x['fn'],pct(x['precision']),pct(x['recall']),pct(x['f1']),pct(x['recall_low'])+'--'+pct(x['recall_high'])) for x in r]
a=read('publication_intake_table.csv')
ir=[(esc(x['cohort']),x['cap'],f"{float(x['mean_missing']):.3f}",f"{float(x['mean_distinct_dois']):.3f}",f"{float(x['mean_gain']):.3f}",x['runs_redundant_missing'],x['runs_redundant_distinct']) for x in a]
text='% Requires booktabs. Undefined precision shown as --.\n'+table('llrrrrrrrr',['Cohort','DOI mode','Pos.','TP','FP','FN','Prec.','Recall','F1',r'95\% recall CI'],pr,'Cross-source pairwise outcomes for the revised matcher. Recall intervals are Wilson intervals over positive works.','tab:acl-expanded-pairs')+table('lrrrrrr',['Cohort','Cap','Missing','Distinct','Gain','Redund. M','Redund. D'],ir,'Mean distinct works over 1,000 paired permutations after deduplication. Gain is missing minus distinct DOI. Redundancy columns count permutations with redundant slots.','tab:acl-expanded-intake')
(R/'publication_tables.tex').write_text(text)
