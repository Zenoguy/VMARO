from capture import ROOT,batch,endpoint
jobs=[
 ("R2-S01-pub-retry","Crossref",endpoint("10.1056/nejmoa2021436")),
 ("R2-A05-target","DataCite","https://api.datacite.org/dois/10.5281/zenodo.14860717"),
 ("R2-A04-repository","repository page","https://www.preprints.org/manuscript/202203.0261"),
 ("R2-A06-repository","repository page","https://www.preprints.org/manuscript/202307.0074"),
 ("R2-A07-publisher","publisher page","https://www.nature.com/articles/s41598-026-82411-y"),
 ("R2-A08-publisher","publisher page","https://onlinelibrary.wiley.com/doi/10.1002/bse.71928"),
 ("R2-A09-publisher","publisher page","https://www.frontiersin.org/journals/oral-health/articles/10.3389/froh.2026.1994916/full"),
 ("R2-A11-publisher","publisher page","https://www.emerald.com/qjps/article/18/4/437/1330295/Social-Conflict-and-the-Predatory-State"),
 ("R2-S01-repository","repository page","https://www.medrxiv.org/content/10.1101/2020.06.22.20137273v1"),
 ("R2-S01-publisher","publisher page","https://pubmed.ncbi.nlm.nih.gov/32678530/"),
 ("R2-N04-publisher","publisher page","https://journals.plos.org/plospathogens/article?id=10.1371/journal.ppat.1008048"),
]
batch(jobs,"evidence_page_requests.json")
