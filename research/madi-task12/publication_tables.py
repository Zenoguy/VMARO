"""Generate manuscript-ready LaTeX tables from the reconciled CSVs."""
import csv
from pathlib import Path
R=Path(__file__).resolve().parent
def read(n):
    with (R/n).open() as f:return list(csv.DictReader(f))
def pct(v):return f'{float(v)*100:.2f}'+r'\%'
def table(spec,header,rows,caption,label):
    return '\n'.join([r'\begin{table*}[t]',r'\centering',r'\small',r'\begin{tabular}{'+spec+'}',r'\toprule',' & '.join(header)+r' \\',r'\midrule',*(' & '.join(map(str,row))+r' \\' for row in rows),r'\bottomrule',r'\end{tabular}',r'\caption{'+caption+'}',r'\label{'+label+'}',r'\end{table*}',''])
names={'crossref':'Crossref','open_alex':'OpenAlex','pooled_replay_instances':'Pooled','unique_endpoint_pairs_descriptive':'Unique pairs'}
meth={'current':'Current grouped','direct':'Hard-veto direct','hard-veto':'Hard-veto grouped','affirmative':'Affirmative grouped','part':'Numbered-part ablation'}
a=read('audit_distribution.csv')
ar=[(names[r['scope']],*[r[k] for k in ('metadata supports match','suspected nonduplicate','unresolved','publisher-confirmed false merge','total')]) for r in a]
m=read('labelled_metrics.csv')
mr=[(names[r['scope']],meth[r['method']],r['tp'],r['fp'],r['fn'],pct(r['labelled_recall']),pct(r['labelled_f1']),r['unlabelled']) for r in m]
b=read('prediction_precision_bounds.csv')
br=[(meth[r['method']],r['known_labelled_true'],r['outside_labels'],r['confirmed_false_outside'],pct(r['strict_lower'])+'--'+pct(r['strict_upper'])) for r in b if r['scope']=='pooled_replay_instances']
text='% Requires booktabs. All counts refer to replay instances except the unique-pair row.\n'+table('lrrrrr',['Replay','Supported','Suspected','Unresolved','Confirmed false','Total'],ar,'Audit reconciliation. Supported and suspected are evidence triage categories and unresolved links have uncertain identity.','tab:madi-audit')+table('llrrrrrr',['Replay','Method','TP','FP','FN','Recall','F1','Unlabelled'],mr,'Performance on supplied labelled pairs and number of emitted pairs outside the supplied labels. All labelled precisions equal 1; this does not establish all-predictions precision.','tab:madi-labelled')+table('lrrrr',['Method','Labelled TP','Unlabelled','Known false outside','Precision bounds'],br,'Logical bounds on precision over emitted replay instances conditional on supplied labels and archived confirmed false cases. These are identification bounds, not confidence intervals.','tab:madi-bounds')
(R/'publication_tables.tex').write_text(text)
