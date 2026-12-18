import concurrent.futures
import json
from pathlib import Path
from urllib.parse import quote

d=Path(__file__).resolve().parent
scope={"__file__":str(d/"retrieve.py")}
exec((d/"retrieve.py").read_text().split("with concurrent.futures.ThreadPoolExecutor")[0].replace('(d/"pilot_ids.json").write_text(json.dumps(pilot,indent=2)+"\\n")',''),scope)
get=scope["get"]
selected=json.loads((d/"frame_selection.json").read_text())["selected"]
skip={"A01","A02","A03","A04","A21","A22","A23","A24"}
unavailable={r["id"].removesuffix("-pub") for r in json.loads((d/"retrieval_log.json").read_text()) if r["id"].endswith("-pub") and r["http_status"]!="200"}
claimants=[]
jobs=[]
for row in selected:
    cid=row["candidate_id"]
    if cid in skip or cid in unavailable:continue
    pub=json.loads((d/"snapshots"/(cid+"-pub.json")).read_text())["message"]
    edges={v["id"].lower().removeprefix("https://doi.org/") for v in pub.get("relation",{}).get("has-preprint",[]) if v.get("id-type")=="doi"}
    for i,doi in enumerate(sorted(edges-{row["pre"]}),1):
        claim_id=f"C-{cid}-{i}"
        claimants.append(dict(candidate_id=claim_id,anchor=cid,pre=doi,pub=row["pub"]))
        jobs.append((claim_id+"-pre","Crossref",f"https://api.crossref.org/works/{quote(doi,safe='/')}"))
(d/"claimants.json").write_text(json.dumps(claimants,indent=2)+"\n")
sources={
"A05":"https://www.researchsquare.com/article/rs-2893081/v1",
"A10":"https://www.preprints.org/manuscript/202112.0254",
"A13":"https://www.researchprotocols.org/2021/6/e24887/authors",
"A14":"https://preprints.jmir.org/preprint/27248/accepted",
"A15":"https://humanfactors.jmir.org/2022/1/e34674/",
"A16":"https://preprints.jmir.org/preprint/64893",
"A17":"https://gmd.copernicus.org/articles/15/4689/2022/gmd-15-4689-2022-discussion.html",
"A18":"https://egusphere.copernicus.org/preprints/2023/egusphere-2023-613/",
"A19":"https://mr.copernicus.org/articles/1/1/2020/mr-1-1-2020-discussion.html",
"A20":"https://hgss.copernicus.org/articles/15/27/2024/hgss-15-27-2024-discussion.html",
"B01":"https://aclanthology.org/N19-1423/",
"B02":"https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html",
"B03":"https://link.springer.com/chapter/10.1007/978-3-319-46493-0_38",
"B04":"https://www.cv-foundation.org/openaccess/content_iccv_2015/html/Girshick_Fast_R-CNN_ICCV_2015_paper.html",
"B05":"https://pubmed.ncbi.nlm.nih.gov/27295650/",
"OPENALEX":"https://api.openalex.org/works/https://doi.org/10.2196/34674",
}
for cid,url in sources.items():
    jobs.append((cid+"-evidence","arXiv" if cid!="OPENALEX" else "OpenAlex",url))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
    results=list(executor.map(get,jobs))
for result in results:
    if result["id"].endswith("-evidence") and result["id"]!="OPENALEX-evidence":
        result["source"]="publisher or repository evidence page"
(d/"extra_retrieval_log.json").write_text(json.dumps(results,indent=2)+"\n")
print(len(claimants),{code:sum(r["http_status"]==code for r in results) for code in sorted({r["http_status"] for r in results})})
