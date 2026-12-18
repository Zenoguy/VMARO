import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

p=Path(__file__).resolve().parent
rows=json.loads((p/"heldout_results.json").read_text())
uncertainty=json.loads((p/"uncertainty.json").read_text())
labels=["Char TF-IDF · 0.80","Char TF-IDF · 0.50","Char TF-IDF · 0.475",
        "Token Jaccard · 0.80","Token Jaccard · 0.50","Token Jaccard · 0.450",
        "Affirmative hybrid · 0.650","Original production"]
colors=["#9a6847","#677d99","#16628c"]*2+["#537849","#594b80"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig,axes=plt.subplots(1,3,figsize=(12.4,4.8),sharey=True)
for ax,(scope,title) in zip(axes,(("direct","Direct pair F1"),("group_induced","Group-induced pair F1"),("b3","B³ F1"))):
    for i,r in enumerate(rows):
        v=r[scope]["f1"]
        bound=uncertainty["intervals"][r["id"]][scope]["f1"]
        ax.hlines(i,bound["lower"],bound["upper"],color=colors[i],linewidth=1.5)
        ax.scatter(v,i,color=colors[i],s=32,zorder=4)
    ax.set_title(title,fontweight="bold")
    ax.set_xlim(.55,1)
    ax.set_xticks([.6,.7,.8,.9,1])
    ax.set_xlabel("F1")
    ax.grid(axis="x",color="#dbe4eb")
    ax.set_axisbelow(True)
axes[0].set_yticks(range(len(labels)),labels)
axes[0].invert_yaxis()
fig.suptitle("Cora frozen held-out evaluation",x=.18,ha="left",fontsize=15,fontweight="bold")
fig.text(.18,.875,"512 records · 56 works · 95% reference-work bootstrap intervals")
fig.subplots_adjust(left=.18,right=.985,bottom=.15,top=.78,wspace=.14)
fig.savefig(p/"heldout_f1_intervals.png",dpi=200)
plt.close(fig)

dev=json.loads((p.parent/"cora-threshold-v1-1/outputs/expanded_threshold_metrics.json").read_text())
with (p.parent/"baseline-task2/outputs/lexical/comparison_metrics.csv").open(newline="") as f:
    hist=list(csv.DictReader(f))
names={"character_tfidf":("Character TF-IDF","Char 3-5 gram TF-IDF cosine"),
       "token_jaccard":("Token Jaccard","Title token Jaccard")}
fig,axes=plt.subplots(1,2,figsize=(10,4.35),sharey=True)
for ax,(key,(title,hist_rule)) in zip(axes,names.items()):
    held=[r for r in rows if r["method"]==key]
    hist_points={float(r["threshold"]):float(r["f1"]) for r in hist if r["dataset"]=="Cora" and r["rule"]==hist_rule}
    x=np.arange(3)
    fresh=[r["direct"]["f1"] for r in held]
    d=[next(z["f1"] for z in dev if z["method"]==key and z["kind"]=="direct" and z["threshold"]==r["threshold"]) for r in held]
    y=[hist_points.get(r["threshold"],np.nan) for r in held]
    ax.scatter(x-.14,y,color="#9a6847",marker="s",label="Historical full corpus",s=42)
    ax.scatter(x,d,color="#577892",marker="^",label="Development",s=42)
    ax.scatter(x+.14,fresh,color="#186347",marker="o",label="Frozen held-out",s=42)
    ax.set_xticks(x,[f"{label}\n{r['threshold']:.3f}" for label,r in zip(("Published","v1","v1.1"),held)])
    ax.set_title(title,fontweight="bold")
    ax.grid(axis="y",color="#dbe4eb")
    ax.set_ylim(.725,.92)
    ax.set_axisbelow(True)
axes[0].set_ylabel("Direct pair F1")
fig.suptitle("Lexical operating points across Cora evaluations",x=.08,ha="left",fontsize=15,fontweight="bold")
fig.text(.08,.865,"Historical full-corpus exposure includes the held-out works. Missing markers indicate untested historical cutoffs.")
handles,labels=axes[0].get_legend_handles_labels()
fig.legend(handles,labels,loc="lower center",ncol=3,frameon=False,bbox_to_anchor=(.5,.018))
fig.subplots_adjust(left=.08,right=.98,bottom=.25,top=.76,wspace=.14)
fig.savefig(p/"lexical_protocol_comparison.png",dpi=200)
plt.close(fig)
