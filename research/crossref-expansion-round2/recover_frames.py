from capture import API, PREFIXES, batch, endpoint
from urllib.parse import urlencode
jobs=[]
for s,p in PREFIXES.items():
    params=dict(filter=f"prefix:{p},type:posted-content,relation.type:is-preprint-of,from-posted-date:2019-01-01,until-posted-date:2025-12-31",
                rows=60,sort="posted",order="desc",select="DOI,title,author,relation,type,posted,publisher,group-title,URL")
    jobs.append((f"frame-{s}-projection","Crossref frame",API[:-1]+"?"+urlencode(params)))
r=batch(jobs,"frame_projection_requests.json")
fallback=[]
for (s,p),row in zip(PREFIXES.items(),r):
    if row["http_status"] not in ("200",):
        fallback.append((f"frame-{s}-projection-updated","Crossref frame",row["url"].replace("sort=posted","sort=updated")))
if fallback:
    batch(fallback,"frame_projection_fallback_requests.json")
batch([("P07-pre","DataCite","https://api.datacite.org/dois/10.48550/arXiv.1908.08345"),
       ("P07-pub","Crossref",endpoint("10.18653/v1/d19-1387")),
       ("P07-arxiv","arXiv page","https://arxiv.org/abs/1908.08345"),
       ("P07-publisher","publisher page","https://aclanthology.org/D19-1387/"),
       ("P07-openalex","OpenAlex","https://api.openalex.org/works/https://doi.org/10.18653/v1/D19-1387"),
       ("P06-official","publisher page","https://proceedings.mlr.press/v119/zhang20ae.html")],"pilot_correction_requests.json")
