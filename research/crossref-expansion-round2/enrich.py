import json
from capture import ROOT,batch,endpoint
selected=json.loads((ROOT/'selection.json').read_text())['selected']
batch([(r['candidate_id']+'-'+role,'Crossref',endpoint(r[role])) for r in selected for role in ('pre','pub')],"selected_endpoint_requests.json")
