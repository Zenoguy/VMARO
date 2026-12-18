import concurrent.futures
import datetime as dt
import hashlib
import json
import subprocess
from pathlib import Path
from urllib.parse import quote

d=Path(__file__).resolve().parent
s=json.loads((d/"frame_selection.json").read_text())["selected"]
pilot=[
("B01","1810.04805","10.18653/v1/n19-1423"),
("B02","1512.03385","10.1109/cvpr.2016.90"),
("B03","1603.05027","10.1007/978-3-319-46493-0_38"),
("B04","1504.08083","10.1109/iccv.2015.169"),
("B05","1506.01497","10.1109/tpami.2016.2577031"),
]
(d/"pilot_ids.json").write_text(json.dumps(pilot,indent=2)+"\n")
jobs=[]
for r in s:
    for role in ("pre","pub"):
        doi=r[role]
        jobs.append((r["candidate_id"]+"-"+role,"Crossref",f"https://api.crossref.org/works/{quote(doi,safe='/')}"))
for cid, arxiv, doi in pilot:
    jobs.extend([(cid+"-pub","Crossref",f"https://api.crossref.org/works/{quote(doi,safe='/')}"),
                 (cid+"-pre","DataCite",f"https://api.datacite.org/dois/10.48550/arXiv.{arxiv}"),
                 (cid+"-agency","Crossref registration agency",f"https://api.crossref.org/works/10.48550/arXiv.{arxiv}/agency"),
                 (cid+"-repository","arXiv",f"https://arxiv.org/abs/{arxiv}")])

def get(job):
    id,source,url=job
    name=id+(".html" if source=="arXiv" else ".json")
    p=d/"snapshots"/name
    run=subprocess.run(["curl","-q","-LsS","--connect-timeout","10","--max-time","27","--retry","1","--retry-delay","1","-A","VMARO-Crossref-Research/1.0","-o",str(p),"-w","%{http_code}\n%{url_effective}",url],capture_output=True,text=True)
    parts=run.stdout.splitlines()
    return dict(id=id,source=source,url=url,http_status=parts[0] if parts else None,
                effective_url=parts[1] if len(parts)>1 else None,
                retrieved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                snapshot=f"snapshots/{name}" if p.exists() else None,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None,
                error=run.stderr.strip() or None)

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
    results=list(executor.map(get,jobs))
(d/"retrieval_log.json").write_text(json.dumps(results,indent=2)+"\n")
print({status:sum(x["http_status"]==status for x in results) for status in sorted({x["http_status"] or '' for x in results})})
