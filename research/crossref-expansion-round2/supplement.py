import json
from capture import ROOT,batch,endpoint
candidates=[
 ("R2-S01","10.1101/2020.06.22.20137273","10.1056/nejmoa2021436","medRxiv","Clinical medicine","RECOVERY"),
 ("R2-S02","10.31234/osf.io/785qu","10.1177/2515245918797607","PsyArXiv","Psychological methods","PSA"),
 ("R2-C01","10.21203/rs.3.rs-1369858/v1","10.1007/s11367-022-02116-y","Research Square","Sustainability assessment","social-footprint"),
 ("R2-C02","10.21203/rs.3.rs-1369858/v2","10.1007/s11367-022-02116-y","Research Square","Sustainability assessment","social-footprint"),
 ("R2-C03","10.21203/rs.3.rs-5109482/v1","10.1038/s41598-026-83843-2","Research Square","Urban ecology","streetscape"),
 ("R2-C04","10.21203/rs.3.rs-5109482/v2","10.1038/s41598-026-83843-2","Research Square","Urban ecology","streetscape"),
 ("R2-C05","10.21203/rs.3.rs-5109482/v3","10.1038/s41598-026-83843-2","Research Square","Urban ecology","streetscape"),
]
(ROOT/"supplement_ids.json").write_text(json.dumps(candidates,indent=2)+"\n")
jobs=[]
seen=set()
for cid,pre,pub,*_ in candidates:
    jobs.append((cid+"-pre","Crossref",endpoint(pre)))
    if pub not in seen:
        jobs.append((cid+"-pub","Crossref",endpoint(pub)));seen.add(pub)
jobs.extend([
 ("R2-A02-pre-retry","Crossref",endpoint("10.5194/egusphere-2024-3882")),
 ("R2-A03-pub-retry","Crossref",endpoint("10.5194/essd-15-3111-2023")),
 ("P02-pre-retry","DataCite","https://api.datacite.org/dois/10.48550/arXiv.1906.11239"),
 ("R2-N04-pub","Crossref",endpoint("10.1371/journal.ppat.1008048")),
 ("R2-S01-institution","institutional page","https://research-information.bris.ac.uk/en/publications/dexamethasone-in-hospitalised-patients-with-covid-19/"),
 ("R2-S02-repository","repository page","https://www.psyarxiv.org/preprint/785qu/v1"),
 ("R2-A05-repository","repository page","https://zenodo.org/records/14860717"),
 ("R2-A01-repository","repository page","https://egusphere.copernicus.org/preprints/2024/egusphere-2024-2894/"),
 ("R2-A02-repository","repository page","https://egusphere.copernicus.org/preprints/2025/egusphere-2024-3882/"),
 ("R2-A03-publisher","publisher page","https://essd.copernicus.org/articles/15/3111/2023/essd-15-3111-2023-discussion.html"),
 ("R2-A10-repository","repository page","https://www.biorxiv.org/content/10.1101/686568v1"),
 ("R2-A11-repository","repository page","https://osf.io/preprints/socarxiv/7qhd8"),
 ("R2-A11-index","institutional page","https://www.ndl.iitkgp.ac.in/re_document/osf_socarxiv/osf_socarxiv/7qhd8"),
])
batch(jobs,"supplement_requests.json")
