import concurrent.futures
import datetime as dt
import hashlib
import json
import subprocess
from pathlib import Path
from urllib.parse import urlencode,quote

ROOT=Path(__file__).resolve().parent
API="https://api.crossref.org/works/"
PREFIXES={"rxiv":"10.1101","researchsquare":"10.21203","preprintsorg":"10.20944","psyarxiv":"10.31234","socarxiv":"10.31235","copernicus":"10.5194","authorea":"10.22541"}
PILOT=[
 ("P01","1906.11238","10.3847/2041-8213/ab0ec7","https://iopscience.iop.org/article/10.3847/2041-8213/ab0ec7","astronomy","EHT"),
 ("P02","1906.11239","10.3847/2041-8213/ab0c96","https://iopscience.iop.org/article/10.3847/2041-8213/ab0c96","astronomy","EHT"),
 ("P03","1602.03837","10.1103/physrevlett.116.061102","https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.116.061102","gravitational physics","LIGO"),
 ("P04","1710.05832","10.1103/physrevlett.119.161101","https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.119.161101","gravitational physics","LIGO"),
 ("P05","1910.13461","10.18653/v1/2020.acl-main.703","https://aclanthology.org/2020.acl-main.703/","natural language processing","NLP"),
 ("P06","1912.08777","10.18653/v1/2020.emnlp-main.372","https://aclanthology.org/2020.emnlp-main.372/","natural language processing","NLP"),
]

def fetch(id,kind,url):
    suffix=".html" if kind.endswith("page") else ".json"
    path=ROOT/"snapshots"/(id+suffix)
    if path.exists():
        raise FileExistsError(path)
    r=subprocess.run(["curl","-q","-LsS","--connect-timeout","8","--max-time","18","-A","VMARO bibliographic research/2","-o",str(path),"-w","%{http_code}\n%{url_effective}",url],text=True,capture_output=True)
    lines=r.stdout.splitlines()
    body=path.read_bytes() if path.exists() else None
    return dict(id=id,source=kind,url=url,http_status=lines[0] if lines else None,
                effective_url=lines[1] if len(lines)>1 else None,
                retrieved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                snapshot=str(path.relative_to(ROOT)) if body is not None else None,
                sha256=hashlib.sha256(body).hexdigest() if body is not None else None,error=r.stderr.strip() or None)

def batch(jobs,output):
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e:
        results=list(e.map(lambda job:fetch(*job),jobs))
    (ROOT/output).write_text(json.dumps(results,indent=2)+"\n")
    return results

def endpoint(doi):
    return API+quote(doi,safe='/')

def frames():
    def query(prefix,sort):
        return API[:-1]+"?"+urlencode(dict(filter=f"prefix:{prefix},type:posted-content,relation.type:is-preprint-of,from-posted-date:2019-01-01,until-posted-date:2025-12-31",
                 rows=60,sort=sort,order="desc",select="DOI,title,author,relation,type,posted,publisher,group-title,URL,subtype"))
    first=batch([(f"frame-{s}","Crossref frame",query(p,"posted")) for s,p in PREFIXES.items()],"frame_requests.json")
    fallback=[]
    for (s,p),r in zip(PREFIXES.items(),first):
        if r["http_status"]!="200":
            fallback.append((f"frame-{s}-updated","Crossref frame",query(p,"updated")))
    if fallback:
        batch(fallback,"frame_fallback_requests.json")
    jobs=[]
    for id,arxiv,pub,link,_,_ in PILOT:
        jobs.extend([(id+"-pre","DataCite",f"https://api.datacite.org/dois/10.48550/arXiv.{arxiv}"),
                     (id+"-pub","Crossref",endpoint(pub)),(id+"-arxiv","arXiv page",f"https://arxiv.org/abs/{arxiv}"),
                     (id+"-publisher","publisher page",link),
                     (id+"-openalex","OpenAlex",f"https://api.openalex.org/works/https://doi.org/{pub}")])
    jobs.append(("LIGO-publications","institutional page","https://www.ligo.caltech.edu/page/ligo-publications"))
    batch(jobs,"pilot_requests.json")
    (ROOT/"pilot.json").write_text(json.dumps(PILOT,indent=2)+"\n")

if __name__=="__main__":
    frames()
