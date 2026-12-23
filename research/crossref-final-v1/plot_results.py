"""Publication figures from frozen result artifacts, without rerunning the matcher."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

D=Path(__file__).resolve().parent
data=json.loads((D/"results.json").read_text())
unc=json.loads((D/"paired_block_uncertainty.json").read_text())
lookup={(r["scope"],r["condition"]):r for r in data["metrics"]}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.titlesize":12,
                     "axes.labelsize":10,"pdf.fonttype":42,"svg.fonttype":"none",
                     "axes.spines.top":False,"axes.spines.right":False})

def save(fig,stem):
    for ext in ("pdf","png","svg"):
        fig.savefig(D/f"{stem}.{ext}",dpi=300,bbox_inches="tight",facecolor="white")
    plt.close(fig)

fig,ax=plt.subplots(figsize=(7.2,3.8),layout="constrained")
scope="primary_version_pairs_and_ordinary_negatives"
x=np.arange(3)
width=.32
for pos,cond,col,label in [(-width/2,"A","#286E9E","A · original metadata"),(width/2,"B","#D68738","B · masked metadata")]:
    r=lookup[scope,cond]
    for i,k in enumerate(("precision","recall","f1")):
        value=r[k]
        if value is None:
            ax.text(i+pos,.045,"undef.",ha="center",va="bottom",fontsize=8,color=col)
            continue
        interval=unc[scope]["statistics"][k][cond]["interval_95_percentile"]
        err=None if not interval else [[value-interval[0]],[interval[1]-value]]
        ax.bar(i+pos,value,width,color=col,label=label if i==0 or (cond=="B" and i==1) else None)
        if err and err[0][0]>=0 and err[1][0]>=0:
            ax.errorbar(i+pos,value,yerr=err,fmt="none",color="#263238",capsize=4,lw=1.1)
        ax.text(i+pos,(interval[1] if interval else value)+.025,f"{value:.2f}",ha="center",fontsize=9)
ax.set_xticks(x,["Precision","Recall","F1"])
ax.set_ylim(0,1.14)
ax.set_ylabel("Score")
ax.set_title("Paired version-matching performance",pad=26)
ax.text(.5,1.02,"46 positive pairs · 8 ordinary negatives · 34 dependency blocks",transform=ax.transAxes,fontsize=9,ha="center")
ax.legend(loc="upper center",bbox_to_anchor=(.5,-.12),ncol=2,frameon=False)
ax.grid(axis="y",alpha=.22)
ax.set_axisbelow(True)
save(fig,"figure1_paired_performance")

fig,axs=plt.subplots(1,2,figsize=(8.2,3.8),layout="constrained")
positive=[("Version pairs","category:version_positive"),("Archival / retrospective","category:archival_retrospective")]
negative=[("Ordinary negatives","category:ordinary_negative"),("Ancillary negatives","category:ancillary_negative")]
for ax,rows,title,good,bad in [(axs[0],positive,"Same-work comparisons","tp","fn"),(axs[1],negative,"Different-work comparisons","tn","fp")]:
    labels=[]; successes=[]; failures=[]
    for label,scope in rows:
        for condition in ("A","B"):
            v=lookup[scope,condition]
            labels.append(f"{label} (n={v['pairs']}) · {condition}")
            successes.append(v[good])
            failures.append(v[bad])
    y=np.arange(len(labels))
    good_fraction=[a/(a+b) for a,b in zip(successes,failures)]
    bad_fraction=[b/(a+b) for a,b in zip(successes,failures)]
    ax.barh(y,good_fraction,color="#286E9E",label="Correct")
    ax.barh(y,bad_fraction,left=good_fraction,color="#D68738",label="Error")
    for i,(a,b) in enumerate(zip(successes,failures)):
        if a: ax.text(good_fraction[i]/2,i,str(a),ha="center",va="center",color="white",fontsize=9)
        if b: ax.text(good_fraction[i]+bad_fraction[i]/2,i,str(b),ha="center",va="center",color="#222222",fontsize=9)
    ax.set_yticks(y,labels,fontsize=9)
    ax.invert_yaxis()
    ax.set_title(title)
    ax.set_xlabel("Fraction of scored pairs")
    ax.set_xlim(0,1)
axs[0].legend(loc="lower center",bbox_to_anchor=(1.17,-.26),ncol=2,frameon=False)
save(fig,"figure2_scope_outcomes")

fig,ax=plt.subplots(figsize=(7.2,3.9),layout="constrained")
rows=[("Primary panel · recall","primary_version_pairs_and_ordinary_negatives","recall"),("Primary panel · F1","primary_version_pairs_and_ordinary_negatives","f1"),
      ("Supervisor + Round 2 · recall","supervisor_and_round2_only","recall"),
      ("Supervisor + Round 2 · F1","supervisor_and_round2_only","f1"),
      ("All eligible · recall","all_eligible_comparisons","recall"),
      ("All eligible · F1","all_eligible_comparisons","f1")]
for i,(name,sc,stat) in enumerate(rows):
    a,b=lookup[sc,"A"][stat],lookup[sc,"B"][stat]
    p=a-b
    lo,hi=unc[sc]["statistics"][stat]["A_minus_B"]["interval_95_percentile"]
    ax.errorbar(p,i,xerr=[[p-lo],[hi-p]],fmt="o",color="#286E9E",capsize=4)
    ax.text(hi+.02,i,f"{p:.2f} [{lo:.2f}, {hi:.2f}]",va="center",fontsize=8)
ax.set_yticks(range(len(rows)),[r[0] for r in rows])
ax.invert_yaxis()
ax.axvline(0,color="#555555",lw=1,ls="--")
ax.set_xlim(-.02,1.08)
ax.set_xlabel("Original minus masked score")
ax.set_title("Paired dependency-block bootstrap differences")
ax.grid(axis="x",alpha=.2)
save(fig,"figure3_paired_uncertainty")
