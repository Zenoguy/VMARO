import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent/"outputs"
rows=json.loads((out/"expanded_threshold_metrics.json").read_text())
config=json.loads((out/"selected_threshold_configuration.json").read_text())
selected={m["name"]:m["threshold"] for m in config["methods"]}
labels={"character_tfidf":"Character TF-IDF","token_jaccard":"Token Jaccard"}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
for name,(x,y) in {"f1_threshold":("threshold","f1"),"precision_recall":("recall","precision")}.items():
    fig,axes=plt.subplots(1,2,figsize=(10.8,4.4),sharey=True)
    handles={}
    for ax,(method,title) in zip(axes,labels.items()):
        direct=[r for r in rows if r["method"]==method and r["kind"]=="direct"]
        grouped=[r for r in rows if r["method"]==method and r["kind"]=="group_induced"]
        for label,series,style,color,marker in (
            ("Expanded direct grid",[r for r in direct if r["threshold"]<=.50],"-","#185a88","o"),
            ("Retained v1 direct grid",[r for r in direct if r["threshold"]>=.50],"--","#95603d","s"),
            ("Complete-link diagnostic",grouped,":","#51744c","^"),
        ):
            handles[label],=ax.plot([r[x] for r in series],[r[y] for r in series],
                                    style,color=color,marker=marker,markersize=4,linewidth=1.8)
        best=next(r for r in direct if r["threshold"]==selected[method])
        handles["Selected cutoff"]=ax.scatter(best[x],best[y],s=140,marker="*",color="#b9284b",zorder=6)
        boundary=next(r for r in direct if r["threshold"]==.50)
        if x=="threshold":
            ax.axvline(.50,color="#788793",linewidth=.9,alpha=.55)
        else:
            ax.scatter(boundary[x],boundary[y],s=85,facecolors="none",edgecolors="#57505b",zorder=5)
        ax.set_title(f"{title}  ·  selected {selected[method]:.3f}",loc="left",fontweight="bold")
        ax.set_xlabel("Similarity threshold" if x=="threshold" else "Pairwise recall")
        ax.grid(color="#dfe6ec",linewidth=.7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Pairwise F1" if y=="f1" else "Pairwise precision")
    fig.suptitle("Cora lexical threshold boundary investigation",x=.09,ha="left",fontsize=15,fontweight="bold")
    fig.text(.09,.875,"Development only  ·  783 records, 56 reference works  ·  v1 grid began at 0.50")
    fig.legend(handles.values(),handles.keys(),loc="lower center",bbox_to_anchor=(.5,.02),
               ncol=4,frameon=False,fontsize=9)
    fig.subplots_adjust(left=.09,right=.985,bottom=.21,top=.77,wspace=.13)
    fig.savefig(out/f"{name}.png",dpi=200)
    plt.close(fig)
