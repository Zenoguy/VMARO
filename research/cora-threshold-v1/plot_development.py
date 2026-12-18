import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

root = Path(__file__).resolve().parent
out = root/"outputs"
rows = json.loads((out/"development_threshold_metrics.json").read_text())
config = json.loads((out/"selected_threshold_configuration.json").read_text())
selected = {m["name"]:m["development_metrics"] for m in config["methods"]}
archive = root.parent/"baseline-task2/archive/paper/reproduction/results/comparison_metrics.csv"
rules = {"Char 3-5 gram TF-IDF cosine":"character_tfidf","Title token Jaccard":"token_jaccard"}
with archive.open(newline="") as f:
    historical = [dict(method=rules[r["rule"]],**{k:float(r[k]) for k in ("threshold","precision","recall","f1")})
                  for r in csv.DictReader(f) if r["dataset"]=="Cora" and r["rule"] in rules]
labels = {"character_tfidf":"Character TF-IDF","token_jaccard":"Token Jaccard","affirmative_hybrid":"Affirmative hybrid"}
comparison=[]
for past in historical:
    dev = next(r for r in rows if r["method"]==past["method"] and r["threshold"]==past["threshold"])
    comparison.append(dict(method=past["method"],threshold=past["threshold"],
        **{f"{name}_{key}":r[key] for name,r in (("development",dev),("historical_full_corpus",past))
           for key in ("precision","recall","f1")}))
with (out/"historical_comparison.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=comparison[0])
    writer.writeheader()
    writer.writerows(comparison)

palette={"Development · direct":"#175888","Historical full corpus · exploratory":"#935a38",
         "Development · group-induced":"#507448","Selected cutoff":"#bf294d"}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
for kind in ("f1_threshold","precision_recall"):
    f1 = kind=="f1_threshold"
    x,y=("threshold","f1") if f1 else ("recall","precision")
    fig,axes=plt.subplots(1,3,figsize=(12.4,4.3),sharey=True)
    handles={}
    for ax,(method,title) in zip(axes,labels.items()):
        series=[("Development · direct",[r for r in rows if r["method"]==method and r["kind"]=="direct"],"-","o"),
                ("Historical full corpus · exploratory",[r for r in historical if r["method"]==method],"--","s"),
                ("Development · group-induced",[r for r in rows if r["method"]==method and r["kind"]=="group_induced"],":","^")]
        for label,points,style,marker in series:
            if points:
                handles[label],=ax.plot([r[x] for r in points],[r[y] for r in points],style,marker=marker,
                                       markersize=4,color=palette[label],linewidth=1.7)
        best=selected[method]
        handles["Selected cutoff"]=ax.scatter(best[x],best[y],marker="*",s=130,color=palette["Selected cutoff"],zorder=5)
        if f1:
            ax.xaxis.set_major_locator(MultipleLocator(.10))
            ax.set_xlim(.48,.97)
            ax.set_ylim(.72,.91)
        else:
            ax.xaxis.set_major_locator(MultipleLocator(.05))
            ax.set_xlim(.66,.98)
            ax.set_ylim(.72,.85)
        ax.set_title(f"{title}  ·  selected {best['threshold']:.2f}",loc="left",fontweight="bold",fontsize=10.5)
        ax.set_xlabel("Similarity threshold" if f1 else "Pairwise recall")
        ax.grid(axis="both",color="#dce3e9",linewidth=.7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Pairwise F1" if f1 else "Pairwise precision")
    fig.suptitle("Cora development threshold validation",fontweight="bold",x=.07,ha="left",fontsize=15)
    fig.text(.07,.88,"Development: 783 records, 56 works  •  Historical: 1,295 records, 112 works",fontsize=10)
    fig.legend(handles.values(),handles.keys(),loc="lower center",bbox_to_anchor=(.5,.025),ncol=4,frameon=False,fontsize=9)
    fig.subplots_adjust(left=.07,right=.985,bottom=.22,top=.78,wspace=.17)
    fig.savefig(out/f"{kind}.png",dpi=205)
    fig.savefig(out/f"{kind}.pdf")
    plt.close(fig)
